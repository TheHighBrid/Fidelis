"""Native-grid texture retention and contour restraint metrics."""
from __future__ import annotations

import tempfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from fidelis.eval.roi_normalization import normalize_rois_to_target as _normalize_rois_to_target

_TEXTURE_ROI_KINDS = frozenset({"fabric", "crema", "skin", "hair"})
_CONTOUR_ROI_KINDS = frozenset({"hardware", "seam", "logo", "text"})
_SPECTRAL_MEMORY_THRESHOLD = 4_000_000
_MEMMAP_PIXEL_THRESHOLD = 16_000_000
_MAX_PERCENTILE_SAMPLES = 1_000_000
_PERCENTILE_HIST_BINS = 65536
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
def _memmap_plane(shape: tuple[int, int], dtype: np.dtype | type) -> Iterator[np.ndarray]:
    """Yield a temporary array, backed by memmap above _MEMMAP_PIXEL_THRESHOLD."""
    dt = np.dtype(dtype)
    height, width = int(shape[0]), int(shape[1])
    if height * width <= _MEMMAP_PIXEL_THRESHOLD:
        yield np.empty((height, width), dtype=dt)
        return
    with tempfile.TemporaryDirectory(prefix="fidelis-tex-") as temp:
        path = Path(temp) / "plane.dat"
        plane = np.memmap(path, dtype=dt, mode="w+", shape=(height, width))
        try:
            yield plane
        finally:
            plane.flush()
            plane._mmap.close()
            del plane


def _float32_plane(shape: tuple[int, int]) -> Iterator[np.ndarray]:
    return _memmap_plane(shape, np.float32)


def _bool_plane(shape: tuple[int, int]) -> Iterator[np.ndarray]:
    return _memmap_plane(shape, bool)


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


def _percentile_lerp_f32(v_lo: np.float32, v_hi: np.float32, idx: float) -> float:
    lo = int(np.floor(idx))
    t = np.float32(idx - lo)
    diff = np.float32(v_hi - v_lo)
    if t >= np.float32(0.5):
        return float(np.float32(v_hi - diff * np.float32(1.0 - t)))
    return float(np.float32(v_lo + diff * t))


def _stream_min_max_count(iter_strips: Callable[[], Iterator[np.ndarray]]) -> tuple[float, float, int]:
    lo_val = float("inf")
    hi_val = float("-inf")
    total = 0
    for chunk in iter_strips():
        if chunk.size:
            total += int(chunk.size)
            lo_val = min(lo_val, float(chunk.min()))
            hi_val = max(hi_val, float(chunk.max()))
    return lo_val, hi_val, total


def _stream_window_hist(
    iter_strips: Callable[[], Iterator[np.ndarray]],
    lo_val: float,
    hi_val: float,
    bins: int,
) -> tuple[np.ndarray, int, float, float, int]:
    hist = np.zeros(bins, dtype=np.int64)
    span = hi_val - lo_val
    count_below = 0
    win_count = 0
    win_min = float("inf")
    win_max = float("-inf")
    for chunk in iter_strips():
        if not chunk.size:
            continue
        count_below += int(np.count_nonzero(chunk < lo_val))
        in_win = chunk[(chunk >= lo_val) & (chunk <= hi_val)]
        if in_win.size:
            win_count += int(in_win.size)
            win_min = min(win_min, float(in_win.min()))
            win_max = max(win_max, float(in_win.max()))
            if span > 0.0:
                scaled = np.clip(
                    np.floor(((in_win - lo_val) / span) * (bins - 1)).astype(np.int64),
                    0,
                    bins - 1,
                )
                hist += np.bincount(scaled, minlength=bins)
    return hist, count_below, win_min, win_max, win_count


def _stream_pivot_stats(
    iter_strips: Callable[[], Iterator[np.ndarray]],
    pivot: float,
) -> tuple[int, int, np.float32 | None, np.float32 | None]:
    lt_count = eq_count = 0
    max_lt: np.float32 | None = None
    min_gt: np.float32 | None = None
    for chunk in iter_strips():
        if not chunk.size:
            continue
        lt_mask = chunk < pivot
        lt_n = int(np.count_nonzero(lt_mask))
        lt_count += lt_n
        if lt_n:
            s_max = chunk[lt_mask].max()
            max_lt = s_max if max_lt is None or s_max > max_lt else max_lt
        eq_count += int(np.count_nonzero(chunk == pivot))
        gt_mask = chunk > pivot
        if np.any(gt_mask):
            s_min = chunk[gt_mask].min()
            min_gt = s_min if min_gt is None or s_min < min_gt else min_gt
    return lt_count, eq_count, max_lt, min_gt


def _resolve_stream_plateau(
    iter_strips: Callable[[], Iterator[np.ndarray]],
    bounds: tuple[float, float],
    k0: int,
    k1: int,
    idx: float,
) -> float:
    lo_val, hi_val = bounds
    while lo_val < hi_val:
        pivot: float | None = None
        for chunk in iter_strips():
            in_win = chunk[(chunk >= lo_val) & (chunk <= hi_val)]
            if in_win.size:
                vals, counts = np.unique(in_win, return_counts=True)
                pivot = float(vals[int(np.argmax(counts))])
                break
        if pivot is None:
            return lo_val
        lt_count, eq_count, max_lt, min_gt = _stream_pivot_stats(iter_strips, pivot)
        pivot_f32 = np.float32(pivot)
        if lt_count <= k0 and k1 < lt_count + eq_count:
            return float(pivot_f32)
        if k0 == lt_count - 1 and k1 == lt_count and max_lt is not None:
            return _percentile_lerp_f32(max_lt, pivot_f32, idx)
        if k0 == lt_count + eq_count - 1 and k1 == lt_count + eq_count and min_gt is not None:
            return _percentile_lerp_f32(pivot_f32, min_gt, idx)
        if k1 < lt_count and max_lt is not None:
            hi_val = float(max_lt)
        elif min_gt is not None:
            lo_val = float(min_gt)
        else:
            return float(pivot_f32)
    return lo_val


def _collect_window_percentile(
    iter_strips: Callable[[], Iterator[np.ndarray]],
    bounds: tuple[float, float],
    k0: int,
    k1: int,
    idx: float,
) -> float:
    lo_val, hi_val = bounds
    samples: list[np.ndarray] = []
    exact_below = 0
    collected = 0
    for chunk in iter_strips():
        if not chunk.size:
            continue
        exact_below += int(np.count_nonzero(chunk < lo_val))
        in_win = chunk[(chunk >= lo_val) & (chunk <= hi_val)]
        if in_win.size:
            collected += int(in_win.size)
            if collected > _MAX_PERCENTILE_SAMPLES:
                del samples
                return _resolve_stream_plateau(iter_strips, (lo_val, hi_val), k0, k1, idx)
            samples.append(in_win)
    if not samples:
        return lo_val
    merged = np.sort(np.concatenate(samples))
    v0 = merged[min(max(k0 - exact_below, 0), merged.size - 1)]
    v1 = merged[min(max(k1 - exact_below, 0), merged.size - 1)]
    return _percentile_lerp_f32(v0, v1, idx)


def _bounded_stream_percentile(
    iter_strips: Callable[[], Iterator[np.ndarray]],
    pct: float,
    total_count: int | None = None,
) -> float:
    if total_count is not None and total_count <= _MAX_PERCENTILE_SAMPLES:
        chunks = [c for c in iter_strips() if c.size]
        merged = np.concatenate(chunks) if chunks else np.empty(0, dtype=np.float32)
        return float(np.percentile(merged, pct))
    lo_val, hi_val, total = _stream_min_max_count(iter_strips)
    if total == 0:
        return float(np.percentile(np.empty(0, dtype=np.float32), pct))
    if total <= _MAX_PERCENTILE_SAMPLES:
        chunks = [c for c in iter_strips() if c.size]
        return float(np.percentile(np.concatenate(chunks), pct))
    if lo_val == hi_val:
        return lo_val
    idx = (float(pct) / 100.0) * (total - 1)
    k0, k1 = int(np.floor(idx)), int(np.ceil(idx))
    bins = _PERCENTILE_HIST_BINS
    for _ in range(6):
        hist, count_below, win_min, win_max, win_count = _stream_window_hist(
            iter_strips, lo_val, hi_val, bins
        )
        if win_count == 0 or win_min == win_max:
            return win_min if win_count else lo_val
        span = hi_val - lo_val
        cdf = np.cumsum(hist)
        b0 = min(int(np.searchsorted(cdf, (k0 - count_below) + 1, side="left")), bins - 1)
        b1 = min(int(np.searchsorted(cdf, (k1 - count_below) + 1, side="left")), bins - 1)
        step = span / (bins - 1)
        new_lo = max(win_min, lo_val + (b0 - 0.5) * step) if b0 > 0 else win_min
        new_hi = min(win_max, lo_val + (b1 + 1.5) * step)
        win_slice = int(cdf[b1]) - (int(cdf[b0 - 1]) if b0 > 0 else 0)
        lo_val, hi_val = new_lo, new_hi
        if win_slice <= _MAX_PERCENTILE_SAMPLES or hi_val <= lo_val:
            break
    return _collect_window_percentile(iter_strips, (lo_val, hi_val), k0, k1, idx)


def _iter_masked_plane_strips(plane: np.ndarray, mask: np.ndarray | None) -> Iterator[np.ndarray]:
    height = plane.shape[0]
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        if mask is None:
            yield np.asarray(plane[y0:y1], dtype=np.float32).ravel()
        else:
            m_s = mask[y0:y1]
            if np.any(m_s):
                yield np.asarray(plane[y0:y1][m_s], dtype=np.float32)


def _fill_texture_pool_mask(pool_mask: np.ndarray, rois: Sequence[Mapping[str, Any]] | None) -> int:
    h, w = pool_mask.shape
    norm_rois = _normalize_rois_to_target(rois, (h, w), roi_space="target")
    texture_rois = [
        r for r in norm_rois
        if r["policy"] == "texture_allowed" or r["kind"] in _TEXTURE_ROI_KINDS
    ]
    if not texture_rois:
        for y0 in range(0, h, _STRIP_ROWS):
            pool_mask[y0 : min(h, y0 + _STRIP_ROWS)] = True
        return h * w
    for y0 in range(0, h, _STRIP_ROWS):
        pool_mask[y0 : min(h, y0 + _STRIP_ROWS)] = False
    for r in texture_rois:
        rx, ry, rw, rh = r["rect"]
        pool_mask[ry : ry + rh, rx : rx + rw] = True
    for r in norm_rois:
        if (r["policy"] == "preserve" or r["override"] == "lock" or r["kind"] in _CONTOUR_ROI_KINDS) and r["override"] != "unlock":
            rx, ry, rw, rh = r["rect"]
            pool_mask[ry : ry + rh, rx : rx + rw] = False
    pool_count = 0
    for y0 in range(0, h, _STRIP_ROWS):
        pool_count += int(np.count_nonzero(pool_mask[y0 : min(h, y0 + _STRIP_ROWS)]))
    return pool_count


def _texture_interior_mask(
    y_bic: np.ndarray,
    pool_mask: np.ndarray,
    pool_count: int,
    interior_mask: np.ndarray,
) -> tuple[bool, int]:
    height = y_bic.shape[0]
    with _float32_plane(y_bic.shape) as mag_ref:
        _fill_sobel_magnitude(y_bic, mag_ref)
        def _iter_pool() -> Iterator[np.ndarray]:
            return _iter_masked_plane_strips(mag_ref, pool_mask)

        low_t = max(2.0, _bounded_stream_percentile(_iter_pool, 25.0, pool_count))
        high_t = max(low_t + 1.0, _bounded_stream_percentile(_iter_pool, 80.0, pool_count))
        interior_count = 0
        for y0 in range(0, height, _STRIP_ROWS):
            y1 = min(height, y0 + _STRIP_ROWS)
            mag_s = mag_ref[y0:y1]
            int_s = pool_mask[y0:y1] & (mag_s >= low_t) & (mag_s <= high_t)
            interior_mask[y0:y1] = int_s
            interior_count += int(np.count_nonzero(int_s))
    min_interior = min(64, max(1, pool_count // 2))
    return interior_count < min_interior, interior_count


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

    bands = {"mid": (0.06, 0.25, True)}
    with _bool_plane((h, w)) as pool_mask, _bool_plane((h, w)) as interior_mask:
        pool_count = _fill_texture_pool_mask(pool_mask, rois)
        if pool_count == 0:
            return _texture_unavailable("empty_texture_roi_pool")
        with _float32_plane((h, w)) as y_bic:
            _fill_bt709_luminance(bicubic_rgb, y_bic)
            use_pool, interior_count = _texture_interior_mask(
                y_bic, pool_mask, pool_count, interior_mask
            )
            active_mask = pool_mask if use_pool else interior_mask
            active_count = pool_count if use_pool else interior_count
            var_bic, baseline = _highpass_statistics(y_bic, active_mask, bands, variance=True)
        with _float32_plane((h, w)) as y_cand:
            _fill_bt709_luminance(candidate_rgb, y_cand)
            var_cand, candidate = _highpass_statistics(y_cand, active_mask, bands, variance=True)

    var_ratio, midband_ratio = _compute_texture_ratios(var_cand, candidate, var_bic, baseline)
    passed = (var_ratio >= 1.0) and (midband_ratio >= 1.0)
    return {
        "interior_texture_variance_ratio": round(var_ratio, 6),
        "interior_midband_energy_ratio": round(midband_ratio, 6),
        "interior_pixel_count": int(active_count),
        "passed": bool(passed),
        "reason": None if passed else "texture_smoothed_below_bicubic",
    }


def _fill_roi_scope_mask(roi_mask: np.ndarray, norm_rois: Sequence[Mapping[str, Any]]) -> int:
    h = roi_mask.shape[0]
    for y0 in range(0, h, _STRIP_ROWS):
        roi_mask[y0 : min(h, y0 + _STRIP_ROWS)] = False
    for r in norm_rois:
        rx, ry, rw, rh = r["rect"]
        roi_mask[ry : ry + rh, rx : rx + rw] = True
    count = 0
    for y0 in range(0, h, _STRIP_ROWS):
        count += int(np.count_nonzero(roi_mask[y0 : min(h, y0 + _STRIP_ROWS)]))
    return count


def _dilate_contour_core(
    contour_core: np.ndarray, roi_mask: np.ndarray | None, band_out: np.ndarray
) -> int:
    height = contour_core.shape[0]
    kernel5 = np.ones((5, 5), np.uint8)
    count = 0
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        sy0 = max(0, y0 - _SOBEL_MORPHO_PAD)
        sy1 = min(height, y1 + _SOBEL_MORPHO_PAD)
        sl = slice(y0 - sy0, y1 - sy0)
        dil_s = cv2.dilate(contour_core[sy0:sy1].astype(np.uint8), kernel5, iterations=1)[sl] > 0
        if roi_mask is not None:
            dil_s &= roi_mask[y0:y1]
        band_out[y0:y1] = dil_s
        count += int(np.count_nonzero(dil_s))
    return count


def _contour_band(
    y_bic: np.ndarray, rois: Sequence[Mapping[str, Any]] | None, band_out: np.ndarray
) -> int:
    h, w = y_bic.shape
    norm_rois = _normalize_rois_to_target(rois, (h, w), roi_space="target")
    roi_ctx = _bool_plane((h, w)) if norm_rois else nullcontext(None)
    with roi_ctx as roi_mask, _bool_plane((h, w)) as contour_core:
        scope_count = _fill_roi_scope_mask(roi_mask, norm_rois) if roi_mask is not None else h * w
        with _float32_plane((h, w)) as mag_ref:
            _fill_sobel_magnitude(y_bic, mag_ref)
            def _iter_scope() -> Iterator[np.ndarray]:
                return _iter_masked_plane_strips(mag_ref, roi_mask)

            edge_thresh = max(12.0, _bounded_stream_percentile(_iter_scope, 90.0, scope_count))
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
            for y0 in range(0, h, _STRIP_ROWS):
                y1 = min(h, y0 + _STRIP_ROWS)
                band_out[y0:y1] = roi_mask[y0:y1] if roi_mask is not None else True
            return scope_count
        return _dilate_contour_core(contour_core, roi_mask, band_out)


def _iter_excursion_strips(
    y_cand: np.ndarray, y_bic: np.ndarray, contour_band: np.ndarray
) -> Iterator[np.ndarray]:
    height = y_bic.shape[0]
    kernel5 = np.ones((5, 5), np.uint8)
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
        yield exc_s[m_s]


def _contour_excursion(
    y_cand: np.ndarray, y_bic: np.ndarray, contour_band: np.ndarray, contour_count: int
) -> tuple[float, float, float]:
    def _iter_exc() -> Iterator[np.ndarray]:
        return _iter_excursion_strips(y_cand, y_bic, contour_band)

    if contour_count <= _MAX_PERCENTILE_SAMPLES:
        chunks = [c for c in _iter_exc() if c.size]
        band_exc = np.concatenate(chunks) if chunks else np.empty(0, dtype=np.float32)
        return (
            float(np.mean(band_exc)),
            float(np.percentile(band_exc, 95)),
            float(np.mean(band_exc > 2.0)),
        )
    sum_exc = 0.0
    gt2_count = 0
    total = 0
    for chunk in _iter_exc():
        if chunk.size:
            sum_exc += float(np.sum(chunk, dtype=np.float64))
            gt2_count += int(np.count_nonzero(chunk > 2.0))
            total += int(chunk.size)
    overshoot_mean = sum_exc / max(total, 1)
    overshoot_frac = gt2_count / max(total, 1)
    overshoot_p95 = _bounded_stream_percentile(_iter_exc, 95.0, total)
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
    with _bool_plane((h, w)) as contour_band, _float32_plane((h, w)) as y_cand:
        _fill_bt709_luminance(candidate_rgb, y_cand)
        with _float32_plane((h, w)) as y_bic:
            _fill_bt709_luminance(bicubic_rgb, y_bic)
            contour_count = _contour_band(y_bic, rois, contour_band)
            _, baseline = _highpass_statistics(y_bic, contour_band, bands)
            overshoot_mean, overshoot_p95, overshoot_frac = _contour_excursion(
                y_cand, y_bic, contour_band, contour_count
            )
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
        "contour_pixel_count": int(contour_count),
        "passed": not failed,
        "reason": "oversharpening_halo_ringing" if failed else None,
    }
