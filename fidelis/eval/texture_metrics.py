"""Native-grid texture retention and contour restraint metrics."""
from __future__ import annotations

import tempfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import ExitStack, contextmanager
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
def _temp_plane(shape: tuple[int, int], dtype: Any) -> Iterator[np.ndarray]:
    """Yield a temporary 2D plane, backed by memmap above _MEMMAP_PIXEL_THRESHOLD."""
    height, width = int(shape[0]), int(shape[1])
    dt = np.dtype(dtype)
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


@contextmanager
def _float32_plane(shape: tuple[int, int]) -> Iterator[np.ndarray]:
    """Yield a temporary float32 plane, backed by memmap above _MEMMAP_PIXEL_THRESHOLD."""
    with _temp_plane(shape, np.float32) as plane:
        yield plane


@contextmanager
def _bool_plane(shape: tuple[int, int]) -> Iterator[np.ndarray]:
    """Yield a temporary bool plane, backed by memmap above _MEMMAP_PIXEL_THRESHOLD."""
    with _temp_plane(shape, bool) as plane:
        yield plane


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


def _strip_window_hist(
    strip_values_fn: Callable[[], Iterator[np.ndarray]],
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
    for vals in strip_values_fn():
        if vals.size == 0:
            continue
        count_below += int(np.count_nonzero(vals < lo_val))
        in_win = vals[(vals >= lo_val) & (vals <= hi_val)]
        if in_win.size:
            win_count += int(in_win.size)
            win_min = min(win_min, float(in_win.min()))
            win_max = max(win_max, float(in_win.max()))
            if span > 0.0:
                scaled = np.clip(
                    np.floor(((in_win - lo_val) / span) * (bins - 1)).astype(np.int64), 0, bins - 1
                )
                hist += np.bincount(scaled, minlength=bins)
    return hist, count_below, win_min, win_max, win_count


def _strip_pivot_stats(
    strip_values_fn: Callable[[], Iterator[np.ndarray]], pivot: float
) -> tuple[int, int, np.float32 | None, np.float32 | None]:
    lt_count = eq_count = 0
    max_lt: np.float32 | None = None
    min_gt: np.float32 | None = None
    for vals in strip_values_fn():
        if vals.size == 0:
            continue
        lt_mask = vals < pivot
        lt_n = int(np.count_nonzero(lt_mask))
        lt_count += lt_n
        if lt_n:
            strip_max_lt = vals[lt_mask].max()
            max_lt = strip_max_lt if max_lt is None or strip_max_lt > max_lt else max_lt
        eq_count += int(np.count_nonzero(vals == pivot))
        gt_mask = vals > pivot
        if np.any(gt_mask):
            strip_min_gt = vals[gt_mask].min()
            min_gt = strip_min_gt if min_gt is None or strip_min_gt < min_gt else min_gt
    return lt_count, eq_count, max_lt, min_gt


def _resolve_strip_plateau(
    strip_values_fn: Callable[[], Iterator[np.ndarray]],
    lo_val: float,
    hi_val: float,
    k0: int,
    k1: int,
    idx: float,
) -> float:
    while lo_val < hi_val:
        pivot: float | None = None
        for vals in strip_values_fn():
            in_win = vals[(vals >= lo_val) & (vals <= hi_val)]
            if in_win.size:
                uvals, counts = np.unique(in_win, return_counts=True)
                pivot = float(uvals[int(np.argmax(counts))])
                break
        if pivot is None:
            return lo_val
        lt_count, eq_count, max_lt, min_gt = _strip_pivot_stats(strip_values_fn, pivot)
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


def _solve_single_percentile(
    strip_values_fn: Callable[[], Iterator[np.ndarray]],
    total: int,
    lo_val: float,
    hi_val: float,
    q: float,
    max_samples: int,
) -> float:
    if lo_val == hi_val:
        return lo_val
    idx = float(np.true_divide(q, 100.0)) * (total - 1)
    k0, k1 = int(np.floor(idx)), int(np.ceil(idx))
    bins = 65536
    lo_w, hi_w = lo_val, hi_val
    for _ in range(6):
        hist, count_below, win_min, win_max, win_count = _strip_window_hist(strip_values_fn, lo_w, hi_w, bins)
        if win_count == 0 or win_min == win_max:
            return win_min if win_count else lo_w
        span = hi_w - lo_w
        cdf = np.cumsum(hist)
        b0 = min(int(np.searchsorted(cdf, (k0 - count_below) + 1, side="left")), bins - 1)
        b1 = min(int(np.searchsorted(cdf, (k1 - count_below) + 1, side="left")), bins - 1)
        step = span / (bins - 1)
        new_lo = max(win_min, lo_w + (b0 - 0.5) * step) if b0 > 0 else win_min
        new_hi = min(win_max, lo_w + (b1 + 1.5) * step)
        win_slice = int(cdf[b1]) - (int(cdf[b0 - 1]) if b0 > 0 else 0)
        lo_w, hi_w = new_lo, new_hi
        if win_slice <= max_samples or hi_w <= lo_w:
            break
    samples: list[np.ndarray] = []
    exact_below = 0
    collected = 0
    for vals in strip_values_fn():
        if vals.size == 0:
            continue
        exact_below += int(np.count_nonzero(vals < lo_w))
        in_win = vals[(vals >= lo_w) & (vals <= hi_w)]
        if in_win.size:
            collected += int(in_win.size)
            if collected > max_samples:
                del samples
                return _resolve_strip_plateau(strip_values_fn, lo_w, hi_w, k0, k1, idx)
            samples.append(in_win)
    if not samples:
        return lo_w
    merged = np.sort(np.concatenate(samples))
    v0 = merged[min(max(k0 - exact_below, 0), merged.size - 1)]
    v1 = merged[min(max(k1 - exact_below, 0), merged.size - 1)]
    return _percentile_lerp_f32(v0, v1, idx)


def _bounded_strip_percentiles(
    strip_values_fn: Callable[[], Iterator[np.ndarray]],
    percentiles: Sequence[float],
    *,
    max_samples: int | None = None,
) -> list[float]:
    limit = max(1, int(_MAX_PERCENTILE_SAMPLES if max_samples is None else max_samples))
    chunks: list[np.ndarray] | None = []
    total = 0
    lo_val = float("inf")
    hi_val = float("-inf")
    for vals in strip_values_fn():
        if vals.size == 0:
            continue
        total += int(vals.size)
        lo_val = min(lo_val, float(vals.min()))
        hi_val = max(hi_val, float(vals.max()))
        if chunks is not None:
            if total <= limit:
                chunks.append(vals)
            else:
                chunks = None
    if total == 0:
        raise IndexError("cannot compute percentile of empty strip sequence")
    if chunks is not None:
        merged = np.concatenate(chunks)
        return [float(v) for v in np.percentile(merged, percentiles)]
    return [_solve_single_percentile(strip_values_fn, total, lo_val, hi_val, q, limit) for q in percentiles]


def _partition_texture_rects(
    shape: tuple[int, int], rois: Sequence[Mapping[str, Any]] | None
) -> tuple[bool, list[list[int]], list[list[int]]]:
    norm_rois = _normalize_rois_to_target(rois, shape, roi_space="target")
    texture_rects = [
        r["rect"]
        for r in norm_rois
        if r["policy"] == "texture_allowed" or r["kind"] in _TEXTURE_ROI_KINDS
    ]
    if not texture_rects:
        return False, [], []
    lock_rects = [
        r["rect"]
        for r in norm_rois
        if (r["policy"] == "preserve" or r["override"] == "lock" or r["kind"] in _CONTOUR_ROI_KINDS)
        and r["override"] != "unlock"
    ]
    return True, texture_rects, lock_rects


def _paint_rects_strip(strip: np.ndarray, y0: int, y1: int, rects: Sequence[Sequence[int]], value: bool) -> None:
    strip_h = y1 - y0
    for rx, ry, rw, rh in rects:
        sy0 = max(0, ry - y0)
        sy1 = min(strip_h, ry + rh - y0)
        if sy1 > sy0:
            strip[sy0:sy1, rx:rx + rw] = value


def _texture_pool_strip(
    y0: int,
    y1: int,
    width: int,
    has_texture_rois: bool,
    texture_rects: Sequence[Sequence[int]],
    lock_rects: Sequence[Sequence[int]],
) -> np.ndarray:
    if not has_texture_rois:
        return np.ones((y1 - y0, width), dtype=bool)
    strip = np.zeros((y1 - y0, width), dtype=bool)
    _paint_rects_strip(strip, y0, y1, texture_rects, True)
    _paint_rects_strip(strip, y0, y1, lock_rects, False)
    return strip


def _count_texture_pool(
    height: int,
    width: int,
    has_texture_rois: bool,
    texture_rects: Sequence[Sequence[int]],
    lock_rects: Sequence[Sequence[int]],
) -> int:
    if not has_texture_rois:
        return height * width
    total = 0
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        strip = _texture_pool_strip(y0, y1, width, True, texture_rects, lock_rects)
        total += int(np.count_nonzero(strip))
    return total


def _populate_interior_mask(
    y_bic: np.ndarray,
    interior_mask: np.ndarray,
    has_texture_rois: bool,
    texture_rects: Sequence[Sequence[int]],
    lock_rects: Sequence[Sequence[int]],
    pool_count: int,
) -> int:
    height, width = y_bic.shape
    with _float32_plane((height, width)) as mag_ref:
        _fill_sobel_magnitude(y_bic, mag_ref)

        def _pool_mag_strips() -> Iterator[np.ndarray]:
            for y0 in range(0, height, _STRIP_ROWS):
                y1 = min(height, y0 + _STRIP_ROWS)
                pool_s = _texture_pool_strip(y0, y1, width, has_texture_rois, texture_rects, lock_rects)
                if np.any(pool_s):
                    yield np.asarray(mag_ref[y0:y1], dtype=np.float32)[pool_s]

        p25, p80 = _bounded_strip_percentiles(_pool_mag_strips, (25.0, 80.0))
        low_t = max(2.0, p25)
        high_t = max(low_t + 1.0, p80)
        interior_count = 0
        for y0 in range(0, height, _STRIP_ROWS):
            y1 = min(height, y0 + _STRIP_ROWS)
            pool_s = _texture_pool_strip(y0, y1, width, has_texture_rois, texture_rects, lock_rects)
            mag_s = mag_ref[y0:y1]
            int_s = pool_s & (mag_s >= low_t) & (mag_s <= high_t)
            interior_mask[y0:y1] = int_s
            interior_count += int(np.count_nonzero(int_s))
    min_interior = min(64, max(1, pool_count // 2))
    if interior_count < min_interior:
        for y0 in range(0, height, _STRIP_ROWS):
            y1 = min(height, y0 + _STRIP_ROWS)
            interior_mask[y0:y1] = _texture_pool_strip(
                y0, y1, width, has_texture_rois, texture_rects, lock_rects
            )
        return pool_count
    return interior_count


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

    has_texture_rois, texture_rects, lock_rects = _partition_texture_rects((h, w), rois)
    pool_count = _count_texture_pool(h, w, has_texture_rois, texture_rects, lock_rects)
    if pool_count == 0:
        return _texture_unavailable("empty_texture_roi_pool")

    bands = {"mid": (0.06, 0.25, True)}
    with _bool_plane((h, w)) as interior_mask:
        with _float32_plane((h, w)) as y_bic:
            _fill_bt709_luminance(bicubic_rgb, y_bic)
            interior_count = _populate_interior_mask(
                y_bic, interior_mask, has_texture_rois, texture_rects, lock_rects, pool_count
            )
            var_bic, baseline = _highpass_statistics(y_bic, interior_mask, bands, variance=True)
        with _float32_plane((h, w)) as y_cand:
            _fill_bt709_luminance(candidate_rgb, y_cand)
            var_cand, candidate = _highpass_statistics(y_cand, interior_mask, bands, variance=True)

    var_ratio, midband_ratio = _compute_texture_ratios(var_cand, candidate, var_bic, baseline)
    passed = (var_ratio >= 1.0) and (midband_ratio >= 1.0)
    return {
        "interior_texture_variance_ratio": round(var_ratio, 6),
        "interior_midband_energy_ratio": round(midband_ratio, 6),
        "interior_pixel_count": int(interior_count),
        "passed": bool(passed),
        "reason": None if passed else "texture_smoothed_below_bicubic",
    }


def _roi_scope_strip(
    y0: int, y1: int, width: int, scope_rects: Sequence[Sequence[int]] | None
) -> np.ndarray | None:
    if scope_rects is None:
        return None
    strip = np.zeros((y1 - y0, width), dtype=bool)
    _paint_rects_strip(strip, y0, y1, scope_rects, True)
    return strip


def _dilate_contour_strips(
    mag_ref: np.ndarray,
    contour_band: np.ndarray,
    scope_rects: Sequence[Sequence[int]] | None,
    edge_thresh: float,
) -> int:
    h, w = mag_ref.shape
    kernel5 = np.ones((5, 5), np.uint8)
    contour_count = 0
    for y0 in range(0, h, _STRIP_ROWS):
        y1 = min(h, y0 + _STRIP_ROWS)
        roi_s = _roi_scope_strip(y0, y1, w, scope_rects)
        if roi_s is not None and not np.any(roi_s):
            contour_band[y0:y1] = False
            continue
        sy0 = max(0, y0 - _SOBEL_MORPHO_PAD)
        sy1 = min(h, y1 + _SOBEL_MORPHO_PAD)
        core_pad = np.asarray(mag_ref[sy0:sy1], dtype=np.float32) >= edge_thresh
        if scope_rects is not None:
            core_pad &= _roi_scope_strip(sy0, sy1, w, scope_rects)
        if not np.any(core_pad):
            contour_band[y0:y1] = False
            continue
        dil_s = cv2.dilate(core_pad.astype(np.uint8), kernel5, iterations=1)[y0 - sy0:y1 - sy0] > 0
        if roi_s is not None:
            dil_s &= roi_s
        contour_band[y0:y1] = dil_s
        contour_count += int(np.count_nonzero(dil_s))
    return contour_count


def _populate_contour_band(
    y_bic: np.ndarray,
    contour_band: np.ndarray,
    rois: Sequence[Mapping[str, Any]] | None,
) -> int:
    h, w = y_bic.shape
    norm_rois = _normalize_rois_to_target(rois, (h, w), roi_space="target")
    scope_rects = [r["rect"] for r in norm_rois] if norm_rois else None
    with _float32_plane((h, w)) as mag_ref:
        _fill_sobel_magnitude(y_bic, mag_ref)

        def _scope_mag_strips() -> Iterator[np.ndarray]:
            for y0 in range(0, h, _STRIP_ROWS):
                y1 = min(h, y0 + _STRIP_ROWS)
                mag_s = np.asarray(mag_ref[y0:y1], dtype=np.float32)
                roi_s = _roi_scope_strip(y0, y1, w, scope_rects)
                if roi_s is None:
                    yield mag_s.ravel()
                elif np.any(roi_s):
                    yield mag_s[roi_s]

        (p90,) = _bounded_strip_percentiles(_scope_mag_strips, (90.0,))
        edge_thresh = max(12.0, p90)
        any_core = False
        for y0 in range(0, h, _STRIP_ROWS):
            y1 = min(h, y0 + _STRIP_ROWS)
            core_s = mag_ref[y0:y1] >= edge_thresh
            roi_s = _roi_scope_strip(y0, y1, w, scope_rects)
            if roi_s is not None:
                core_s &= roi_s
            if np.any(core_s):
                any_core = True
                break
        if not any_core:
            contour_count = 0
            for y0 in range(0, h, _STRIP_ROWS):
                y1 = min(h, y0 + _STRIP_ROWS)
                roi_s = _roi_scope_strip(y0, y1, w, scope_rects)
                fill_s = np.ones((y1 - y0, w), dtype=bool) if roi_s is None else roi_s
                contour_band[y0:y1] = fill_s
                contour_count += int(np.count_nonzero(fill_s))
            return contour_count
        return _dilate_contour_strips(mag_ref, contour_band, scope_rects, edge_thresh)


def _excursion_strips(
    y_cand: np.ndarray, y_bic: np.ndarray, contour_band: np.ndarray
) -> Iterator[np.ndarray]:
    height = y_bic.shape[0]
    kernel5 = np.ones((5, 5), np.uint8)
    for y0 in range(0, height, _STRIP_ROWS):
        y1 = min(height, y0 + _STRIP_ROWS)
        m_s = contour_band[y0:y1]
        active_rows = np.flatnonzero(np.any(m_s, axis=1))
        if active_rows.size == 0:
            continue
        r0, r1 = int(active_rows[0]), int(active_rows[-1]) + 1
        sy0 = max(0, y0 + r0 - _SOBEL_MORPHO_PAD)
        sy1 = min(height, y0 + r1 + _SOBEL_MORPHO_PAD)
        yb_pad = np.asarray(y_bic[sy0:sy1], dtype=np.float32)
        sl = slice(y0 + r0 - sy0, y0 + r1 - sy0)
        lmax_s = cv2.dilate(yb_pad, kernel5)[sl]
        lmin_s = cv2.erode(yb_pad, kernel5)[sl]
        yc_s = np.asarray(y_cand[y0 + r0:y0 + r1], dtype=np.float32)
        exc_s = np.maximum(np.float32(0.0), yc_s - lmax_s) + np.maximum(np.float32(0.0), lmin_s - yc_s)
        yield exc_s[m_s[r0:r1]]


def _contour_excursion_bounded(
    y_cand: np.ndarray,
    y_bic: np.ndarray,
    contour_band: np.ndarray,
    stats: tuple[int, int, int, float, np.float32 | None, float, float],
    limit: int,
) -> tuple[float, float, float]:
    total, zero_count, gt2_count, sum_exc, min_pos, lo_val, hi_val = stats
    overshoot_mean = float(sum_exc / total)
    overshoot_frac = float(gt2_count / total)
    idx = float(np.true_divide(95.0, 100.0)) * (total - 1)
    k0, k1 = int(np.floor(idx)), int(np.ceil(idx))
    if zero_count > k1:
        return overshoot_mean, 0.0, overshoot_frac
    if k0 == zero_count - 1 and k1 == zero_count and min_pos is not None:
        return overshoot_mean, _percentile_lerp_f32(np.float32(0.0), min_pos, idx), overshoot_frac
    if min_pos is not None and float(min_pos) == hi_val:
        return overshoot_mean, float(min_pos), overshoot_frac
    p95 = _solve_single_percentile(
        lambda: _excursion_strips(y_cand, y_bic, contour_band),
        total,
        float(min_pos) if min_pos is not None else lo_val,
        hi_val,
        95.0,
        limit,
    )
    return overshoot_mean, p95, overshoot_frac


def _contour_excursion(y_cand: np.ndarray, y_bic: np.ndarray, contour_band: np.ndarray) -> tuple[float, float, float]:
    limit = max(1, int(_MAX_PERCENTILE_SAMPLES))
    chunks: list[np.ndarray] | None = []
    total = zero_count = gt2_count = 0
    lo_val, hi_val = float("inf"), float("-inf")
    min_pos: np.float32 | None = None
    sum_exc = 0.0
    for exc_s in _excursion_strips(y_cand, y_bic, contour_band):
        if exc_s.size == 0:
            continue
        total += int(exc_s.size)
        lo_val = min(lo_val, float(exc_s.min()))
        hi_val = max(hi_val, float(exc_s.max()))
        zero_count += int(np.count_nonzero(exc_s == 0.0))
        pos = exc_s[exc_s > 0.0]
        if pos.size:
            s_min_pos = np.float32(pos.min())
            min_pos = s_min_pos if min_pos is None or s_min_pos < min_pos else min_pos
        sum_exc += float(np.sum(exc_s, dtype=np.float64))
        gt2_count += int(np.count_nonzero(exc_s > 2.0))
        if chunks is not None:
            if total <= limit:
                chunks.append(exc_s)
            else:
                chunks = None
    if total == 0:
        empty = np.empty(0, dtype=np.float32)
        return float(np.mean(empty)), float(np.percentile(empty, 95)), float(np.mean(empty > 2.0))
    if chunks is not None:
        band_exc = np.concatenate(chunks)
        return float(np.mean(band_exc)), float(np.percentile(band_exc, 95)), float(np.mean(band_exc > 2.0))
    stats = (total, zero_count, gt2_count, sum_exc, min_pos, lo_val, hi_val)
    return _contour_excursion_bounded(y_cand, y_bic, contour_band, stats, limit)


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
    with _bool_plane((h, w)) as contour_band, ExitStack() as stack:
        y_bic = stack.enter_context(_float32_plane((h, w)))
        _fill_bt709_luminance(bicubic_rgb, y_bic)
        contour_count = _populate_contour_band(y_bic, contour_band, rois)
        _, baseline = _highpass_statistics(y_bic, contour_band, bands)
        with _float32_plane((h, w)) as y_cand:
            _fill_bt709_luminance(candidate_rgb, y_cand)
            overshoot_mean, overshoot_p95, overshoot_frac = _contour_excursion(y_cand, y_bic, contour_band)
            # Release y_bic before _highpass_statistics(y_cand) allocates hp + FFT scratch.
            del y_bic
            stack.close()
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
