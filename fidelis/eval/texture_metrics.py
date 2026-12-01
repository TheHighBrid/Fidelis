"""Native-grid texture retention and contour restraint metrics."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from fidelis.eval.roi_normalization import normalize_rois_to_target as _normalize_rois_to_target

_TEXTURE_ROI_KINDS = frozenset({"fabric", "crema", "skin", "hair"})
_CONTOUR_ROI_KINDS = frozenset({"hardware", "seam", "logo", "text"})
_SPECTRAL_MEMORY_THRESHOLD = 4_000_000
_MEMMAP_PIXEL_THRESHOLD = 16_000_000
_STRIP_ROWS = 256
_SOBEL_MORPHO_PAD = 4
_GAUSSIAN_PAD = 16


def _all_finite(arr: np.ndarray) -> bool:
    """Return True if all samples are finite without allocating a full-frame bool mask."""
    if arr.dtype.kind in "biu":
        return True
    height = arr.shape[0]
    for y0 in range(0, height, _STRIP_ROWS):
        if not np.all(np.isfinite(arr[y0:min(height, y0 + _STRIP_ROWS)])):
            return False
    return True


@contextmanager
def _float32_plane(shape: tuple[int, int]) -> Iterator[np.ndarray]:
    """Yield a temporary float32 plane, backed by memmap above _MEMMAP_PIXEL_THRESHOLD."""
    height, width = int(shape[0]), int(shape[1])
    if height * width <= _MEMMAP_PIXEL_THRESHOLD:
        yield np.empty((height, width), dtype=np.float32)
        return
    with tempfile.TemporaryDirectory(prefix="fidelis-tex-") as temp:
        path = Path(temp) / "plane.dat"
        plane = np.memmap(path, dtype=np.float32, mode="w+", shape=(height, width))
        try:
            yield plane
        finally:
            plane.flush()
            plane._mmap.close()
            del plane


def _fill_bt709_luminance(rgb: np.ndarray, out: np.ndarray) -> None:
    height = rgb.shape[0]
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        arr = rgb[y0:y1].astype(np.float32)
        out[y0:y1] = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]


def _bt709_luminance(rgb: np.ndarray) -> np.ndarray:
    out = np.empty(rgb.shape[:2], dtype=np.float32)
    _fill_bt709_luminance(rgb, out)
    return out


def _fill_sobel_magnitude(y_bic: np.ndarray, mag_out: np.ndarray) -> None:
    height = y_bic.shape[0]
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        sy0 = max(0, y0 - _SOBEL_MORPHO_PAD)
        sy1 = min(height, y1 + _SOBEL_MORPHO_PAD)
        yp = np.asarray(y_bic[sy0:sy1], dtype=np.float32)
        sl = slice(y0 - sy0, y1 - sy0)
        gx = cv2.Sobel(yp, cv2.CV_32F, 1, 0, ksize=3)[sl]
        gy = cv2.Sobel(yp, cv2.CV_32F, 0, 1, ksize=3)[sl]
        mag_out[y0:y1] = np.sqrt(gx * gx + gy * gy)


def _radial_frequency_grid(height: int, width: int) -> np.ndarray:
    fy = np.fft.fftshift(np.fft.fftfreq(height))
    fx = np.fft.fftshift(np.fft.fftfreq(width))
    return np.sqrt(fy[:, None] ** 2 + fx[None, :] ** 2)


def _fft_power_spectrum(signal: np.ndarray) -> np.ndarray:
    h, w = signal.shape
    win = np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)
    spec = np.fft.fftshift(np.fft.fft2(signal * win))
    return (np.abs(spec) ** 2) / max(float(h * w), 1.0)


def _spectral_band_means(signal, bands):
    if signal.size > _SPECTRAL_MEMORY_THRESHOLD:
        from fidelis.eval.spectral_memory import spectral_band_means
        return spectral_band_means(signal, bands)
    power = _fft_power_spectrum(signal)
    radius = _radial_frequency_grid(*signal.shape)
    means = {}
    for name, (low, high, inclusive_low) in bands.items():
        mask = ((radius >= low) if inclusive_low else (radius > low)) & (radius <= high)
        means[name] = float(np.mean(power[mask])) if np.any(mask) else 0.0
    return means


def _populate_highpass_plane(y: np.ndarray, mask: np.ndarray, hp: np.ndarray) -> tuple[float, int]:
    height = y.shape[0]
    sum_hp = 0.0
    count = 0
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        sy0 = max(0, y0 - _GAUSSIAN_PAD)
        sy1 = min(height, y1 + _GAUSSIAN_PAD)
        yp = np.asarray(y[sy0:sy1], dtype=np.float32)
        sl = slice(y0 - sy0, y1 - sy0)
        blur_s = cv2.GaussianBlur(yp, (0, 0), sigmaX=2.0)[sl]
        hp_s = yp[sl] - blur_s
        hp[y0:y1] = hp_s
        m_s = mask[y0:y1]
        if np.any(m_s):
            samples = hp_s[m_s]
            sum_hp += float(np.sum(samples, dtype=np.float64))
            count += int(samples.size)
    return sum_hp, count


def _center_and_mask_highpass(
    hp: np.ndarray, mask: np.ndarray, mean: float, *, variance: bool
) -> float | None:
    height = hp.shape[0]
    sq_sum = 0.0
    count = 0
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        hp_s = np.array(hp[y0:y1], dtype=np.float32, copy=True)
        m_s = mask[y0:y1]
        if variance and np.any(m_s):
            samples = hp_s[m_s].astype(np.float64)
            sq_sum += float(np.sum((samples - mean) ** 2, dtype=np.float64))
            count += int(samples.size)
        hp_s -= np.float32(mean)
        hp_s *= m_s
        hp[y0:y1] = hp_s
    if not variance:
        return None
    return float(sq_sum / count) if count > 0 else float("nan")


def _highpass_statistics(y, mask, bands, *, variance=False):
    with _float32_plane(y.shape) as hp:
        sum_hp, count = _populate_highpass_plane(y, mask, hp)
        mean = (sum_hp / count) if count > 0 else 0.0
        var = _center_and_mask_highpass(hp, mask, mean, variance=variance)
        if hasattr(hp, "flush"):
            hp.flush()
        return var, _spectral_band_means(hp, bands)


def _build_texture_pool_mask(shape: tuple[int, int], rois: Sequence[Mapping[str, Any]] | None) -> np.ndarray:
    h, w = shape
    norm_rois = _normalize_rois_to_target(rois, (h, w), roi_space="target")
    texture_rois = [
        r for r in norm_rois
        if r["policy"] == "texture_allowed" or r["kind"] in _TEXTURE_ROI_KINDS
    ]
    if not texture_rois:
        return np.ones((h, w), dtype=bool)
    pool_mask = np.zeros((h, w), dtype=bool)
    for r in texture_rois:
        rx, ry, rw, rh = r["rect"]
        pool_mask[ry:ry + rh, rx:rx + rw] = True
    for r in norm_rois:
        if (r["policy"] == "preserve" or r["override"] == "lock" or r["kind"] in _CONTOUR_ROI_KINDS) and r["override"] != "unlock":
            rx, ry, rw, rh = r["rect"]
            pool_mask[ry:ry + rh, rx:rx + rw] = False
    return pool_mask


def _masked_values_strips(plane: np.ndarray, mask: np.ndarray) -> np.ndarray:
    height = plane.shape[0]
    chunks = []
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        m_s = mask[y0:y1]
        if np.any(m_s):
            chunks.append(np.asarray(plane[y0:y1][m_s], dtype=np.float32))
    return np.concatenate(chunks) if chunks else np.empty(0, dtype=np.float32)


def _texture_interior_mask(y_bic: np.ndarray, pool_mask: np.ndarray) -> np.ndarray:
    height = y_bic.shape[0]
    with _float32_plane(y_bic.shape) as mag_ref:
        _fill_sobel_magnitude(y_bic, mag_ref)
        mag_pool = _masked_values_strips(mag_ref, pool_mask)
        low_t = max(2.0, float(np.percentile(mag_pool, 25)))
        high_t = max(low_t + 1.0, float(np.percentile(mag_pool, 80)))
        del mag_pool
        interior_mask = np.empty_like(pool_mask)
        interior_count = 0
        for y0 in range(0, height, _STRIP_ROWS):
            y1 = min(height, y0 + _STRIP_ROWS)
            mag_s = mag_ref[y0:y1]
            int_s = pool_mask[y0:y1] & (mag_s >= low_t) & (mag_s <= high_t)
            interior_mask[y0:y1] = int_s
            interior_count += int(np.count_nonzero(int_s))
    min_interior = min(64, max(1, int(np.count_nonzero(pool_mask)) // 2))
    return pool_mask if interior_count < min_interior else interior_mask


def _compute_texture_ratios(
    var_cand: float,
    candidate: Mapping[str, float],
    var_bic: float,
    baseline: Mapping[str, float],
) -> tuple[float, float]:
    if var_bic < 1e-6 and var_cand < 1e-6:
        var_ratio = 1.0
    else:
        var_ratio = var_cand / max(var_bic, 1e-6)
    e_mid_cand, e_mid_bic = candidate["mid"], baseline["mid"]
    if e_mid_bic < 1e-9 and e_mid_cand < 1e-9:
        midband_ratio = 1.0
    else:
        midband_ratio = e_mid_cand / max(e_mid_bic, 1e-9)
    return var_ratio, midband_ratio


def _texture_unavailable(reason):
    return {
        "interior_texture_variance_ratio": 0.0,
        "interior_midband_energy_ratio": 0.0,
        "interior_pixel_count": 0,
        "passed": False,
        "reason": reason,
    }


def measure_interior_texture_retention(
    candidate_rgb: np.ndarray,
    bicubic_rgb: np.ndarray,
    *,
    rois: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """F2: Measure native 4x interior texture variance & mid-band spectral energy vs bicubic."""
    h, w = bicubic_rgb.shape[:2]
    if h <= 0 or w <= 0:
        return _texture_unavailable("empty_image_dimensions")
    if not _all_finite(candidate_rgb) or not _all_finite(bicubic_rgb):
        return _texture_unavailable("nonfinite_input")

    pool_mask = _build_texture_pool_mask((h, w), rois)
    if not np.any(pool_mask):
        return _texture_unavailable("empty_texture_roi_pool")

    bands = {"mid": (0.06, 0.25, True)}
    with _float32_plane((h, w)) as y_bic:
        _fill_bt709_luminance(bicubic_rgb, y_bic)
        interior_mask = _texture_interior_mask(y_bic, pool_mask)
        del pool_mask
        var_bic, baseline = _highpass_statistics(y_bic, interior_mask, bands, variance=True)
    with _float32_plane((h, w)) as y_cand:
        _fill_bt709_luminance(candidate_rgb, y_cand)
        var_cand, candidate = _highpass_statistics(y_cand, interior_mask, bands, variance=True)

    var_ratio, midband_ratio = _compute_texture_ratios(var_cand, candidate, var_bic, baseline)
    passed = (var_ratio >= 1.0) and (midband_ratio >= 1.0)
    return {
        "interior_texture_variance_ratio": round(var_ratio, 6),
        "interior_midband_energy_ratio": round(midband_ratio, 6),
        "interior_pixel_count": int(np.count_nonzero(interior_mask)),
        "passed": bool(passed),
        "reason": None if passed else "texture_smoothed_below_bicubic",
    }


def _build_roi_scope_mask(shape: tuple[int, int], rois: Sequence[Mapping[str, Any]] | None) -> np.ndarray | None:
    h, w = shape
    norm_rois = _normalize_rois_to_target(rois, (h, w), roi_space="target")
    if not norm_rois:
        return None
    roi_mask = np.zeros((h, w), dtype=bool)
    for r in norm_rois:
        rx, ry, rw, rh = r["rect"]
        roi_mask[ry:ry + rh, rx:rx + rw] = True
    return roi_mask


def _dilate_contour_core(contour_core: np.ndarray, roi_mask: np.ndarray | None) -> np.ndarray:
    height = contour_core.shape[0]
    kernel5 = np.ones((5, 5), np.uint8)
    band = np.empty_like(contour_core)
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        sy0 = max(0, y0 - _SOBEL_MORPHO_PAD)
        sy1 = min(height, y1 + _SOBEL_MORPHO_PAD)
        sl = slice(y0 - sy0, y1 - sy0)
        dil_s = cv2.dilate(contour_core[sy0:sy1].astype(np.uint8), kernel5, iterations=1)[sl] > 0
        if roi_mask is not None:
            dil_s &= roi_mask[y0:y1]
        band[y0:y1] = dil_s
    return band


def _contour_band(y_bic: np.ndarray, rois: Sequence[Mapping[str, Any]] | None) -> np.ndarray:
    h, w = y_bic.shape
    roi_mask = _build_roi_scope_mask((h, w), rois)
    with _float32_plane((h, w)) as mag_ref:
        _fill_sobel_magnitude(y_bic, mag_ref)
        mag_scope = _masked_values_strips(mag_ref, roi_mask) if roi_mask is not None else mag_ref
        edge_thresh = max(12.0, float(np.percentile(mag_scope, 90)))
        del mag_scope
        contour_core = np.empty((h, w), dtype=bool)
        any_core = False
        for y0 in range(0, h, _STRIP_ROWS):
            y1 = min(h, y0 + _STRIP_ROWS)
            core_s = mag_ref[y0:y1] >= edge_thresh
            if roi_mask is not None:
                core_s &= roi_mask[y0:y1]
            contour_core[y0:y1] = core_s
            if not any_core and np.any(core_s):
                any_core = True
    if not any_core:
        return roi_mask if roi_mask is not None else np.ones((h, w), dtype=bool)
    return _dilate_contour_core(contour_core, roi_mask)


def _contour_excursion(y_cand: np.ndarray, y_bic: np.ndarray, contour_band: np.ndarray) -> tuple[float, float, float]:
    height = y_bic.shape[0]
    kernel5 = np.ones((5, 5), np.uint8)
    chunks = []
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        m_s = contour_band[y0:y1]
        if not np.any(m_s):
            continue
        sy0 = max(0, y0 - _SOBEL_MORPHO_PAD)
        sy1 = min(height, y1 + _SOBEL_MORPHO_PAD)
        yb_pad = np.asarray(y_bic[sy0:sy1], dtype=np.float32)
        sl = slice(y0 - sy0, y1 - sy0)
        lmax_s = cv2.dilate(yb_pad, kernel5)[sl]
        lmin_s = cv2.erode(yb_pad, kernel5)[sl]
        yc_s = np.asarray(y_cand[y0:y1], dtype=np.float32)
        exc_s = np.maximum(np.float32(0.0), yc_s - lmax_s) + np.maximum(np.float32(0.0), lmin_s - yc_s)
        chunks.append(exc_s[m_s])
    band_exc = np.concatenate(chunks) if chunks else np.empty(0, dtype=np.float32)
    overshoot_mean = float(np.mean(band_exc))
    overshoot_p95 = float(np.percentile(band_exc, 95))
    overshoot_frac = float(np.mean(band_exc > 2.0))
    return overshoot_mean, overshoot_p95, overshoot_frac


def _contour_frequency_ratios(candidate: Mapping[str, float], baseline: Mapping[str, float]) -> tuple[float, float]:
    e_nyq_c, e_mid_c = candidate["nyq"], candidate["mid"]
    e_nyq_b, e_mid_b = baseline["nyq"], baseline["mid"]
    ratio_c = e_nyq_c / max(e_mid_c, 1e-9)
    ratio_b = e_nyq_b / max(e_mid_b, 1e-9)
    if ratio_b < 1e-9 and ratio_c < 1e-9:
        nyquist_gain = 1.0
    else:
        nyquist_gain = ratio_c / max(ratio_b, 1e-9)
    return ratio_c, nyquist_gain


def _contour_unavailable(reason):
    return {
        "contour_overshoot_mean": 0.0,
        "contour_overshoot_p95": 0.0,
        "contour_overshoot_frac": 0.0,
        "contour_nyquist_to_midband_ratio": 0.0,
        "contour_nyquist_gain_vs_bicubic": 0.0,
        "contour_pixel_count": 0,
        "passed": False,
        "reason": reason,
    }


def measure_oversharpening_restraint(
    candidate_rgb: np.ndarray,
    bicubic_rgb: np.ndarray,
    *,
    rois: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """F3: Detect oversharpening halos, edge overshoot/undershoot, and Nyquist spikes."""
    h, w = bicubic_rgb.shape[:2]
    if h <= 0 or w <= 0:
        return _contour_unavailable("empty_image_dimensions")
    if not _all_finite(candidate_rgb) or not _all_finite(bicubic_rgb):
        return _contour_unavailable("nonfinite_input")

    bands = {"mid": (0.06, 0.25, True), "nyq": (0.25, 0.50, False)}
    with _float32_plane((h, w)) as y_cand:
        _fill_bt709_luminance(candidate_rgb, y_cand)
        with _float32_plane((h, w)) as y_bic:
            _fill_bt709_luminance(bicubic_rgb, y_bic)
            contour_band = _contour_band(y_bic, rois)
            _, baseline = _highpass_statistics(y_bic, contour_band, bands)
            overshoot_mean, overshoot_p95, overshoot_frac = _contour_excursion(y_cand, y_bic, contour_band)
        _, candidate = _highpass_statistics(y_cand, contour_band, bands)

    ratio_c, nyquist_gain = _contour_frequency_ratios(candidate, baseline)
    failed = (
        overshoot_p95 > 4.0
        or overshoot_frac > 0.05
        or (nyquist_gain > 3.0 and overshoot_mean > 0.5)
    )
    return {
        "contour_overshoot_mean": round(overshoot_mean, 6),
        "contour_overshoot_p95": round(overshoot_p95, 6),
        "contour_overshoot_frac": round(overshoot_frac, 6),
        "contour_nyquist_to_midband_ratio": round(ratio_c, 6),
        "contour_nyquist_gain_vs_bicubic": round(nyquist_gain, 6),
        "contour_pixel_count": int(np.count_nonzero(contour_band)),
        "passed": not failed,
        "reason": "oversharpening_halo_ringing" if failed else None,
    }
