"""Structural ROI protection routing and internal geometric drift screening (F10 / MEL-64).

Explicit protection overrides and manual locks always win. Secondary Sobel
edge attenuation and local patch correlation screen spatial mismatch; neither
is semantic identity proof or OCR perfection.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from numbers import Integral, Real
from typing import Any

import numpy as np
from scipy import ndimage

from fidelis.postprocess.regions import _rgb, _validate_optional_mask

VALID_ROI_KINDS = (
    "skin",
    "hair",
    "fabric",
    "crema",
    "texture",
    "logo",
    "text",
    "seam",
    "hardware",
    "background",
    "highlight",
    "shadow",
    "identity",
    "alpha_boundary",
)
HARD_CONTOUR_ROI_KINDS = (
    "hardware",
    "seam",
    "logo",
    "text",
    "identity",
    "alpha_boundary",
)
INTERIOR_TEXTURE_ROI_KINDS = (
    "skin",
    "hair",
    "fabric",
    "crema",
    "texture",
)
VALID_POLICIES = ("preserve", "texture_allowed")
VALID_OVERRIDES = (None, "lock", "unlock")


def classify_roi_role(kind: str) -> str:
    """Classify an ROI kind into 'hard_contour', 'interior_texture', or 'other'."""
    if kind in HARD_CONTOUR_ROI_KINDS:
        return "hard_contour"
    if kind in INTERIOR_TEXTURE_ROI_KINDS:
        return "interior_texture"
    return "other"


def _luminance(rgb: np.ndarray) -> np.ndarray:
    arr = rgb.astype(np.float32, copy=False)
    return 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]


class RoiValidationError(ValueError, TypeError):
    """Raised when ROI declaration is structurally invalid or has wrong types."""


def _validate_rectangle(rect, rid, width, height):
    if (
        not isinstance(rect, (list, tuple))
        or len(rect) != 4
        or any(isinstance(v, bool) or not isinstance(v, int) for v in rect)
    ):
        raise ValueError(f"ROI {rid}: rect must contain four integers [x, y, w, h]")
    x, y, w, h = rect
    if x < 0 or y < 0 or w < 1 or h < 1 or x + w > width or y + h > height:
        raise ValueError(f"ROI {rid}: rect {list(rect)} out of image bounds {width}x{height}")
    return [x, y, w, h]


def _validate_roi_choices(entry, rid):
    choices = {"kind": VALID_ROI_KINDS, "policy": VALID_POLICIES, "override": VALID_OVERRIDES}
    result = {}
    for key, allowed in choices.items():
        value = entry.get(key)
        if value not in allowed:
            raise ValueError(f"ROI {rid}: invalid {key} {value!r}")
        result[key] = value
    return result


def validate_rois(
    rois: Sequence[dict[str, Any]],
    shape: tuple[int, int],
) -> list[dict[str, Any]]:
    """Validate explicit ROI declarations against image (height, width)."""
    if not isinstance(rois, (list, tuple)):
        raise RoiValidationError("rois must be a sequence of ROI dictionaries")
    height, width = int(shape[0]), int(shape[1])
    if height <= 0 or width <= 0:
        raise ValueError("shape dimensions must be positive integers")

    seen_ids = set()
    normalized: list[dict[str, Any]] = []
    for entry in rois:
        if not isinstance(entry, dict):
            raise RoiValidationError("Each ROI entry must be a JSON/dict object")
        rid = entry.get("id")
        if not isinstance(rid, str) or not rid.strip() or rid in seen_ids:
            raise ValueError(f"Missing, empty, or duplicate ROI id: {rid!r}")
        seen_ids.add(rid)

        normalized.append(
            {
                "id": rid,
                **_validate_roi_choices(entry, rid),
                "rect": _validate_rectangle(entry.get("rect"), rid, width, height),
                "label": str(entry.get("label", rid)),
            }
        )
    return normalized


_DRIFT_STRIP_ROWS = 256
_EDGE_GUARD_MEM_THRESHOLD = 16_000_000
_ROI_SCREEN_STRIP_THRESHOLD = 1_000_000


def _roi_lock_masks_strip(norm_rois, y0: int, y1: int, width: int) -> tuple[np.ndarray, np.ndarray]:
    rows = y1 - y0
    roi_locked = np.zeros((rows, width), dtype=bool)
    explicit_unlock = np.zeros((rows, width), dtype=bool)
    for roi in norm_rois:
        x, y, w, h = roi["rect"]
        sy0, sy1 = max(y0, y), min(y1, y + h)
        if sy0 >= sy1:
            continue
        area = np.s_[sy0 - y0:sy1 - y0, x:x + w]
        if roi["policy"] == "preserve" and roi["override"] is None:
            roi_locked[area] = True
    for roi in norm_rois:
        x, y, w, h = roi["rect"]
        sy0, sy1 = max(y0, y), min(y1, y + h)
        if sy0 >= sy1:
            continue
        area = np.s_[sy0 - y0:sy1 - y0, x:x + w]
        if roi["override"] == "unlock":
            roi_locked[area] = False
            explicit_unlock[area] = True
    for roi in norm_rois:
        x, y, w, h = roi["rect"]
        sy0, sy1 = max(y0, y), min(y1, y + h)
        if sy0 >= sy1:
            continue
        area = np.s_[sy0 - y0:sy1 - y0, x:x + w]
        if roi["override"] == "lock":
            roi_locked[area] = True
            explicit_unlock[area] = False
    return roi_locked, explicit_unlock


def _roi_semantic_masks_strip(norm_rois, roi_locked_s, explicit_unlock_s, y0: int, y1: int) -> tuple[np.ndarray, np.ndarray]:
    shape = roi_locked_s.shape
    hard_contour = roi_locked_s.copy()
    for roi in norm_rois:
        if roi["kind"] in HARD_CONTOUR_ROI_KINDS and roi["override"] != "unlock":
            x, y, w, h = roi["rect"]
            sy0, sy1 = max(y0, y), min(y1, y + h)
            if sy0 < sy1:
                hard_contour[sy0 - y0:sy1 - y0, x:x + w] = True
    hard_contour &= ~explicit_unlock_s

    interior_texture = np.zeros(shape, dtype=bool)
    for roi in norm_rois:
        if (
            roi["kind"] in INTERIOR_TEXTURE_ROI_KINDS
            and roi["policy"] == "texture_allowed"
            and roi["override"] != "lock"
        ):
            x, y, w, h = roi["rect"]
            sy0, sy1 = max(y0, y), min(y1, y + h)
            if sy0 < sy1:
                interior_texture[sy0 - y0:sy1 - y0, x:x + w] = True
    interior_texture &= ~hard_contour
    return hard_contour, interior_texture


def _roi_texture_allowed_strip(norm_rois, y0: int, y1: int, width: int) -> np.ndarray:
    texture_allowed = np.zeros((y1 - y0, width), dtype=bool)
    for roi in norm_rois:
        x, y, w, h = roi["rect"]
        sy0, sy1 = max(y0, y), min(y1, y + h)
        if sy0 >= sy1:
            continue
        area = np.s_[sy0 - y0:sy1 - y0, x:x + w]
        if roi["policy"] == "texture_allowed" and roi["override"] != "lock":
            texture_allowed[area] = True
    for override, allowed in (("unlock", True), ("lock", False)):
        for roi in norm_rois:
            if roi["override"] == override:
                x, y, w, h = roi["rect"]
                sy0, sy1 = max(y0, y), min(y1, y + h)
                if sy0 < sy1:
                    texture_allowed[sy0 - y0:sy1 - y0, x:x + w] = allowed
    return texture_allowed


def _roi_locked_box(norm_rois, x: int, y: int, w: int, h: int) -> np.ndarray:
    locked_strip, _ = _roi_lock_masks_strip(norm_rois, y, y + h, x + w)
    return locked_strip[:, x:x + w]


def _sobel_mag_strip(base_rgb: np.ndarray, y0: int, y1: int) -> np.ndarray:
    height = base_rgb.shape[0]
    sy0 = max(0, y0 - 1)
    sy1 = min(height, y1 + 1)
    lum_s = _luminance(base_rgb[sy0:sy1])
    gx_s = ndimage.sobel(lum_s, axis=1)
    gy_s = ndimage.sobel(lum_s, axis=0)
    return np.sqrt(gx_s * gx_s + gy_s * gy_s)[y0 - sy0:y1 - sy0]


def _percentile_lerp_f32(v_lo: np.float32, v_hi: np.float32, idx: float) -> float:
    lo = int(np.floor(idx))
    t = np.float32(idx - lo)
    diff = np.float32(v_hi - v_lo)
    if t >= np.float32(0.5):
        return float(np.float32(v_hi - diff * np.float32(1.0 - t)))
    return float(np.float32(v_lo + diff * t))


_MAX_PERCENTILE_SAMPLES = 1_000_000


def _sobel_window_hist(
    base_rgb: np.ndarray, lo_val: float, hi_val: float, bins: int
) -> tuple[np.ndarray, int, float, float, int]:
    height = base_rgb.shape[0]
    hist = np.zeros(bins, dtype=np.int64)
    span = hi_val - lo_val
    count_below = 0
    win_count = 0
    win_min = float("inf")
    win_max = float("-inf")
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        mag_s = _sobel_mag_strip(base_rgb, y0, min(height, y0 + _DRIFT_STRIP_ROWS))
        count_below += int(np.count_nonzero(mag_s < lo_val))
        in_win = mag_s[(mag_s >= lo_val) & (mag_s <= hi_val)]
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


def _pivot_partition_stats(base_rgb: np.ndarray, pivot: float) -> tuple[int, int, np.float32 | None, np.float32 | None]:
    height = base_rgb.shape[0]
    lt_count = eq_count = 0
    max_lt: np.float32 | None = None
    min_gt: np.float32 | None = None
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        mag_s = _sobel_mag_strip(base_rgb, y0, min(height, y0 + _DRIFT_STRIP_ROWS))
        lt_mask = mag_s < pivot
        lt_n = int(np.count_nonzero(lt_mask))
        lt_count += lt_n
        if lt_n:
            strip_max_lt = mag_s[lt_mask].max()
            max_lt = strip_max_lt if max_lt is None or strip_max_lt > max_lt else max_lt
        eq_count += int(np.count_nonzero(mag_s == pivot))
        gt_mask = mag_s > pivot
        if np.any(gt_mask):
            strip_min_gt = mag_s[gt_mask].min()
            min_gt = strip_min_gt if min_gt is None or strip_min_gt < min_gt else min_gt
    return lt_count, eq_count, max_lt, min_gt


def _resolve_sobel_plateau(
    base_rgb: np.ndarray, lo_val: float, hi_val: float, k0: int, k1: int, idx: float
) -> float:
    height = base_rgb.shape[0]
    while lo_val < hi_val:
        pivot: float | None = None
        for y0 in range(0, height, _DRIFT_STRIP_ROWS):
            mag_s = _sobel_mag_strip(base_rgb, y0, min(height, y0 + _DRIFT_STRIP_ROWS))
            in_win = mag_s[(mag_s >= lo_val) & (mag_s <= hi_val)]
            if in_win.size:
                vals, counts = np.unique(in_win, return_counts=True)
                pivot = float(vals[int(np.argmax(counts))])
                break
        if pivot is None:
            return lo_val
        lt_count, eq_count, max_lt, min_gt = _pivot_partition_stats(base_rgb, pivot)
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


def _bounded_sobel_percentile_95(base_rgb: np.ndarray) -> float:
    height, width = base_rgb.shape[:2]
    total = height * width
    lo_val, hi_val = float("inf"), float("-inf")
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        mag_s = _sobel_mag_strip(base_rgb, y0, min(height, y0 + _DRIFT_STRIP_ROWS))
        lo_val = min(lo_val, float(mag_s.min()))
        hi_val = max(hi_val, float(mag_s.max()))
    if lo_val == hi_val:
        return lo_val
    idx = 0.95 * (total - 1)
    k0, k1 = int(np.floor(idx)), int(np.ceil(idx))
    bins = 65536
    for _ in range(6):
        hist, count_below, win_min, win_max, win_count = _sobel_window_hist(base_rgb, lo_val, hi_val, bins)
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
    samples: list[np.ndarray] = []
    exact_below = 0
    collected = 0
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        mag_s = _sobel_mag_strip(base_rgb, y0, min(height, y0 + _DRIFT_STRIP_ROWS))
        exact_below += int(np.count_nonzero(mag_s < lo_val))
        in_win = mag_s[(mag_s >= lo_val) & (mag_s <= hi_val)]
        if in_win.size:
            collected += int(in_win.size)
            if collected > _MAX_PERCENTILE_SAMPLES:
                del samples
                return _resolve_sobel_plateau(base_rgb, lo_val, hi_val, k0, k1, idx)
            samples.append(in_win)
    if not samples:
        return lo_val
    merged = np.sort(np.concatenate(samples))
    v0 = merged[min(max(k0 - exact_below, 0), merged.size - 1)]
    v1 = merged[min(max(k1 - exact_below, 0), merged.size - 1)]
    return _percentile_lerp_f32(v0, v1, idx)


def compute_sobel_ref_scale(base_rgb: np.ndarray) -> float:
    """Compute the 95th-percentile Sobel luminance magnitude reference scale."""
    height, width = base_rgb.shape[:2]
    if height * width <= _EDGE_GUARD_MEM_THRESHOLD:
        mag = np.empty((height, width), dtype=np.float32)
        for y0 in range(0, height, _DRIFT_STRIP_ROWS):
            y1 = min(height, y0 + _DRIFT_STRIP_ROWS)
            mag[y0:y1] = _sobel_mag_strip(base_rgb, y0, y1)
        return max(float(np.percentile(mag, 95)), 25.0)
    return max(_bounded_sobel_percentile_95(base_rgb), 25.0)


def _roi_edge_guard(base_rgb, user_edge_guard, use_sobel_heuristic, sobel_strength, max_sobel_guard, suppress):
    edge_guard = (
        np.zeros(base_rgb.shape[:2], dtype=np.float32)
        if user_edge_guard is None
        else np.array(user_edge_guard, dtype=np.float32, copy=True)
    )
    if not use_sobel_heuristic:
        return edge_guard
    height, width = base_rgb.shape[:2]
    strength = float(sobel_strength)
    max_guard = float(max_sobel_guard)
    if height * width <= _EDGE_GUARD_MEM_THRESHOLD:
        mag = np.empty((height, width), dtype=np.float32)
        for y0 in range(0, height, _DRIFT_STRIP_ROWS):
            y1 = min(height, y0 + _DRIFT_STRIP_ROWS)
            mag[y0:y1] = _sobel_mag_strip(base_rgb, y0, y1)
        ref_scale = max(float(np.percentile(mag, 95)), 25.0)
        for y0 in range(0, height, _DRIFT_STRIP_ROWS):
            y1 = min(height, y0 + _DRIFT_STRIP_ROWS)
            strip = np.clip((mag[y0:y1] / ref_scale) * strength, 0.0, max_guard).astype(np.float32)
            strip[suppress[y0:y1]] = 0.0
            np.maximum(edge_guard[y0:y1], strip, out=edge_guard[y0:y1])
        return edge_guard
    ref_scale = compute_sobel_ref_scale(base_rgb)
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        y1 = min(height, y0 + _DRIFT_STRIP_ROWS)
        mag_s = _sobel_mag_strip(base_rgb, y0, y1)
        strip = np.clip((mag_s / ref_scale) * strength, 0.0, max_guard).astype(np.float32)
        strip[suppress[y0:y1]] = 0.0
        np.maximum(edge_guard[y0:y1], strip, out=edge_guard[y0:y1])
    return edge_guard


def _collect_roi_receipt_stats(norm_rois, shape, existing_protected=None):
    height, width = shape
    total_px = max(height * width, 1)
    locked_px = hard_px = interior_px = 0
    roi_locked_flags = [False] * len(norm_rois)
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        y1 = min(height, y0 + _DRIFT_STRIP_ROWS)
        roi_locked_s, explicit_unlock_s = _roi_lock_masks_strip(norm_rois, y0, y1, width)
        hard_s, interior_s = _roi_semantic_masks_strip(norm_rois, roi_locked_s, explicit_unlock_s, y0, y1)
        if existing_protected is not None:
            prot_s = (existing_protected[y0:y1] == 1.0) | roi_locked_s
        else:
            prot_s = roi_locked_s
        locked_px += int(np.count_nonzero(prot_s))
        hard_px += int(np.count_nonzero(hard_s))
        interior_px += int(np.count_nonzero(interior_s))
        for idx, roi in enumerate(norm_rois):
            if roi_locked_flags[idx]:
                continue
            rx, ry, rw, rh = roi["rect"]
            sy0, sy1 = max(y0, ry), min(y1, ry + rh)
            if sy0 < sy1 and np.any(roi_locked_s[sy0 - y0:sy1 - y0, rx:rx + rw]):
                roi_locked_flags[idx] = True
    return {
        "locked_fraction": round(locked_px / total_px, 6),
        "hard_contour_fraction": round(hard_px / total_px, 6),
        "interior_texture_fraction": round(interior_px / total_px, 6),
        "has_interior_texture": interior_px > 0,
        "roi_locked_flags": roi_locked_flags,
    }


def _summarize_rois(norm_rois, flags):
    lists = {
        "locked": [], "unlocked": [], "forced": [],
        "hard": [], "interior": [], "texture_allowed": [], "summary": [],
    }
    for roi, eff_locked in zip(norm_rois, flags):
        if roi["override"] == "unlock":
            lists["unlocked"].append(roi["id"])
        elif roi["override"] == "lock":
            lists["forced"].append(roi["id"])
        if ((roi["policy"] == "preserve" and roi["override"] is None) or roi["override"] == "lock") and eff_locked:
            lists["locked"].append(roi["id"])
        role = classify_roi_role(roi["kind"])
        if role == "hard_contour":
            lists["hard"].append(roi["id"])
        elif role == "interior_texture":
            lists["interior"].append(roi["id"])
        if roi["policy"] == "texture_allowed":
            lists["texture_allowed"].append(roi["id"])
        lists["summary"].append({
            "id": roi["id"], "kind": roi["kind"], "role": role,
            "policy": roi["policy"], "override": roi["override"],
            "effective_locked": eff_locked, "rect": roi["rect"],
        })
    return lists


def build_roi_guard_receipt(
    rois: Sequence[dict[str, Any]],
    shape: tuple[int, int],
    *,
    use_sobel_heuristic: bool = False,
    existing_protected: np.ndarray | None = None,
) -> dict[str, Any]:
    """Build the ROI protection receipt in bounded strip memory without allocating masks."""
    height, width = int(shape[0]), int(shape[1])
    norm_rois = validate_rois(rois, (height, width))
    stats = _collect_roi_receipt_stats(norm_rois, (height, width), existing_protected=existing_protected)
    lists = _summarize_rois(norm_rois, stats["roi_locked_flags"])
    return {
        "schema_version": 1,
        "dimensions": [width, height],
        "roi_count": len(norm_rois),
        "locked_roi_ids": lists["locked"],
        "forced_lock_override_ids": lists["forced"],
        "unlocked_override_ids": lists["unlocked"],
        "locked_fraction": stats["locked_fraction"],
        "sobel_heuristic_enabled": bool(use_sobel_heuristic),
        "sobel_is_semantic_proof": False,
        "sobel_notice": (
            "Sobel luminance gradient is a contrast heuristic only (it also fires on skin "
            "pores/fabric weave and misses low-contrast hardware); it is not semantic proof."
        ),
        "hard_contour_roi_ids": lists["hard"],
        "interior_texture_roi_ids": lists["interior"],
        "texture_allowed_roi_ids": lists["texture_allowed"],
        "hard_contour_fraction": stats["hard_contour_fraction"],
        "interior_texture_fraction": stats["interior_texture_fraction"],
        "sobel_suppressed_in_interior_texture": bool(use_sobel_heuristic and stats["has_interior_texture"]),
        "roi_summary": lists["summary"],
    }


def _populate_roi_mask_planes(
    norm_rois,
    user_protected,
    shape,
    *,
    include_protected: bool = True,
    include_hard_contour: bool = True,
    include_interior_texture: bool = True,
    include_suppress: bool = True,
):
    height, width = shape
    protected = np.empty(shape, dtype=np.float32) if include_protected else None
    hard_contour = np.empty(shape, dtype=np.float32) if include_hard_contour else None
    interior_texture = np.empty(shape, dtype=np.float32) if include_interior_texture else None
    suppress = np.zeros(shape, dtype=bool) if include_suppress else None
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        y1 = min(height, y0 + _DRIFT_STRIP_ROWS)
        roi_locked_s, explicit_unlock_s = _roi_lock_masks_strip(norm_rois, y0, y1, width)
        if protected is not None:
            if user_protected is not None:
                np.maximum(
                    user_protected[y0:y1].astype(np.float32, copy=False),
                    roi_locked_s.astype(np.float32),
                    out=protected[y0:y1],
                )
            else:
                protected[y0:y1] = roi_locked_s
        if hard_contour is not None or interior_texture is not None or suppress is not None:
            hard_s, interior_s = _roi_semantic_masks_strip(norm_rois, roi_locked_s, explicit_unlock_s, y0, y1)
            if hard_contour is not None:
                hard_contour[y0:y1] = hard_s.astype(np.float32)
            if interior_texture is not None:
                interior_texture[y0:y1] = interior_s.astype(np.float32)
            if suppress is not None:
                suppress[y0:y1] = explicit_unlock_s | interior_s
    return protected, hard_contour, interior_texture, suppress


def build_roi_protection_masks(
    base: np.ndarray,
    rois: Sequence[dict[str, Any]],
    *,
    existing_protected: np.ndarray | None = None,
    existing_edge_guard: np.ndarray | None = None,
    use_sobel_heuristic: bool = False,
    sobel_strength: float = 0.35,
    max_sobel_guard: float = 0.65,
    include_masks: Sequence[str] | None = None,
) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """Build explicit ROI protection masks while preserving override precedence."""
    base_rgb = _rgb(base, "base")
    shape = base_rgb.shape[:2]
    norm_rois = validate_rois(rois, shape)
    user_protected = _validate_optional_mask(existing_protected, shape, "existing_protected")
    user_edge_guard = _validate_optional_mask(existing_edge_guard, shape, "existing_edge_guard")
    if not 0.0 <= float(sobel_strength) <= 1.0 or not 0.0 <= float(max_sobel_guard) < 1.0:
        raise ValueError("sobel_strength must be in [0, 1] and max_sobel_guard in [0, 1)")
    wanted = (
        {"protected", "edge_guard", "hard_contour", "interior_texture"}
        if include_masks is None
        else set(include_masks)
    )
    need_edge = "edge_guard" in wanted
    protected, hard_contour, interior_texture, suppress = _populate_roi_mask_planes(
        norm_rois, user_protected, shape,
        include_protected="protected" in wanted,
        include_hard_contour="hard_contour" in wanted,
        include_interior_texture="interior_texture" in wanted,
        include_suppress=need_edge and bool(use_sobel_heuristic),
    )
    edge_guard = (
        _roi_edge_guard(base_rgb, user_edge_guard, use_sobel_heuristic, sobel_strength, max_sobel_guard, suppress)
        if need_edge else None
    )
    receipt = build_roi_guard_receipt(
        norm_rois, shape, use_sobel_heuristic=use_sobel_heuristic, existing_protected=user_protected
    )
    masks = {
        "protected": protected, "edge_guard": edge_guard,
        "hard_contour": hard_contour, "interior_texture": interior_texture,
    }
    return {k: v for k, v in masks.items() if k in wanted and v is not None}, receipt


def _estimate_patch_shift(
    ref_lum: np.ndarray,
    cand_lum: np.ndarray,
    y0: int,
    x0: int,
    y1: int,
    x1: int,
    search_radius: int,
) -> tuple[int, int, float]:
    """Estimate local integer translation (dx, dy) via zero-mean patch SSD inside reference bounds."""
    height, width = ref_lum.shape
    patch_r = ref_lum[y0:y1, x0:x1]
    pr_zm = patch_r - float(np.mean(patch_r))
    c0 = cand_lum[y0:y1, x0:x1]
    ssd_zero = float(np.mean((pr_zm - (c0 - float(np.mean(c0)))) ** 2))

    # Avoid matching noise on flat regions.
    if float(np.var(pr_zm)) < 18.0:
        return 0, 0, 0.0

    best_dx, best_dy = 0, 0
    best_ssd = ssd_zero
    ph, pw = y1 - y0, x1 - x0

    # Visit only in-grid translations, in the original dy/dx order. A huge
    # radius must not spend time iterating over impossible translations.
    for dy in range(max(-search_radius, -y0), min(search_radius, height - y1) + 1):
        cy0 = y0 + dy
        cy1 = cy0 + ph
        for dx in range(max(-search_radius, -x0), min(search_radius, width - x1) + 1):
            if dx == 0 and dy == 0:
                continue
            cx0 = x0 + dx
            cx1 = cx0 + pw
            patch_c = cand_lum[cy0:cy1, cx0:cx1]
            pc_zm = patch_c - float(np.mean(patch_c))
            ssd = float(np.mean((pr_zm - pc_zm) ** 2))
            if ssd < best_ssd:
                best_ssd = ssd
                best_dx, best_dy = dx, dy

    # Only report displacement when shifted patch materially improves zero-mean match (>= 20% SSD drop).
    if best_ssd > ssd_zero * 0.80 or (ssd_zero - best_ssd) < 4.0:
        return 0, 0, 0.0
    improvement = 1.0 - (best_ssd / max(ssd_zero, 1e-6))
    return best_dx, best_dy, float(improvement)


def _gradient_coherence(
    gx_r: np.ndarray,
    gy_r: np.ndarray,
    mag_r: np.ndarray,
    gx_c: np.ndarray,
    gy_c: np.ndarray,
    mag_c: np.ndarray,
) -> float | None:
    edge_mask = mag_r > 15.0
    if not np.any(edge_mask):
        return None
    dot = gx_r[edge_mask] * gx_c[edge_mask] + gy_r[edge_mask] * gy_c[edge_mask]
    denom = mag_r[edge_mask] * mag_c[edge_mask] + 1e-6
    return float(np.mean(np.clip(dot / denom, 0.0, 1.0)))


@dataclass(frozen=True)
class _DriftSettings:
    block_size: int
    search_radius: int
    shift_warn_px: float
    shift_fail_px: float
    min_edge_coherence: float

    def __post_init__(self):
        _validate_integer(self.block_size, 8, "block_size")
        _validate_integer(self.search_radius, 1, "search_radius")
        _validate_threshold(self.shift_warn_px, "shift_warn_px")
        _validate_threshold(self.shift_fail_px, "shift_fail_px")
        _validate_threshold(self.min_edge_coherence, "min_edge_coherence")
        if not 0 <= self.shift_warn_px <= self.shift_fail_px:
            raise ValueError("Shift thresholds require 0 <= warning <= failure")
        if not 0 <= self.min_edge_coherence <= 1:
            raise ValueError("min_edge_coherence must be in [0, 1]")


def _validate_integer(value, minimum, name):
    if isinstance(value, bool) or not isinstance(value, Integral) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def _validate_threshold(value, name):
    if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value):
        raise ValueError(f"{name} must be a finite real number")


def _gradients(luminance):
    gx = ndimage.sobel(luminance, axis=1)
    gy = ndimage.sobel(luminance, axis=0)
    return gx, gy, np.sqrt(gx * gx + gy * gy)


@dataclass(frozen=True)
class _DriftImages:
    base: np.ndarray
    candidate: np.ndarray
    master: np.ndarray | None
    protected: np.ndarray | None

    def make_window(self, y0: int, x0: int, y1: int, x1: int, search_radius: int):
        height, width = self.base.shape[:2]
        pad = search_radius + 1
        sy0 = max(0, y0 - pad)
        sy1 = min(height, y1 + pad)
        sx0 = max(0, x0 - pad)
        sx1 = min(width, x1 + pad)
        ref_lum = _luminance(self.base[sy0:sy1, sx0:sx1])
        cand_lum = _luminance(self.candidate[sy0:sy1, sx0:sx1])
        return _DriftWindow(
            ref_lum=ref_lum,
            cand_lum=cand_lum,
            ref_grads=_gradients(ref_lum),
            cand_grads=_gradients(cand_lum),
            y_offset=sy0,
            x_offset=sx0,
        )


@dataclass(frozen=True)
class _DriftWindow:
    ref_lum: np.ndarray
    cand_lum: np.ndarray
    ref_grads: tuple
    cand_grads: tuple
    y_offset: int
    x_offset: int

    def measure(self, rectangle, search_radius):
        y0, x0, y1, x1 = rectangle
        ry0, ry1 = y0 - self.y_offset, y1 - self.y_offset
        rx0, rx1 = x0 - self.x_offset, x1 - self.x_offset
        dx, dy, improvement = _estimate_patch_shift(
            self.ref_lum, self.cand_lum, ry0, rx0, ry1, rx1, search_radius
        )
        area = np.s_[ry0:ry1, rx0:rx1]
        coherence = _gradient_coherence(
            *(gradient[area] for gradient in self.ref_grads + self.cand_grads)
        )
        return dx, dy, improvement, coherence


def _coherence_flag(images, texture_allowed_s, prot_s, x0, x1, coherence, minimum):
    if coherence is None or coherence >= minimum or np.any(texture_allowed_s[:, x0:x1]):
        return False
    unlocked = prot_s is not None and not np.any(prot_s[:, x0:x1])
    return not (images.master is not None and unlocked)


def _screen_blocks(images, norm_rois, settings, *, include_drift_guard_mask=True, lock_from_rois=False):
    height, width = images.base.shape[:2]
    guard = np.zeros((height, width), dtype=np.float32) if include_drift_guard_mask else None
    step = min(settings.block_size, height, width)
    evaluated = flagged = 0
    max_shift = 0.0
    coherence_values = []
    for y0 in range(0, height, step):
        y1 = min(height, y0 + step)
        if y1 - y0 < 3:
            continue
        window = images.make_window(y0, 0, y1, width, settings.search_radius)
        texture_allowed_s = _roi_texture_allowed_strip(norm_rois, y0, y1, width)
        prot_s = None
        if images.protected is not None:
            prot_s = images.protected[y0:y1] == 1.0
        elif lock_from_rois:
            prot_s, _ = _roi_lock_masks_strip(norm_rois, y0, y1, width)
        for x0 in range(0, width, step):
            x1 = min(width, x0 + step)
            if x1 - x0 < 3:
                continue
            dx, dy, _, coherence = window.measure((y0, x0, y1, x1), settings.search_radius)
            shift = float(np.hypot(dx, dy))
            evaluated += 1
            if coherence is not None:
                coherence_values.append(coherence)
            max_shift = max(max_shift, shift)
            if shift >= settings.shift_warn_px or _coherence_flag(
                images, texture_allowed_s, prot_s, x0, x1, coherence, settings.min_edge_coherence
            ):
                flagged += 1
                if guard is not None:
                    severe = shift >= settings.shift_fail_px or (
                        coherence is not None and coherence < settings.min_edge_coherence - 0.15
                    )
                    area = np.s_[y0:y1, x0:x1]
                    guard[area] = max(float(guard[area].max()), 1.0 if severe else 0.6)
    result = {
        "blocks_evaluated": evaluated, "blocks_flagged": flagged,
        "max_block_shift_px": max_shift,
        "min_block_coherence": round(min(coherence_values), 4) if coherence_values else None,
    }
    if guard is not None:
        result["drift_guard_mask"] = guard
    return result


def _locked_mismatches(images, norm_rois, *, lock_from_rois=False):
    if images.master is None or (images.protected is None and not lock_from_rois):
        return 0
    height, width = images.base.shape[:2]
    mismatches = 0
    for y0 in range(0, height, _DRIFT_STRIP_ROWS):
        y1 = min(height, y0 + _DRIFT_STRIP_ROWS)
        if images.protected is not None:
            locked = images.protected[y0:y1] == 1.0
        else:
            locked, _ = _roi_lock_masks_strip(norm_rois, y0, y1, width)
        if np.any(locked):
            mismatches += int(np.sum(np.any(images.master[y0:y1][locked] != images.base[y0:y1][locked], axis=-1)))
    return mismatches


def _roi_status(expected_locked, master_diff, shift, coherence, texture_allowed, settings):
    if expected_locked and master_diff is not None and master_diff > 0:
        return "LOCK_VIOLATION"
    check_coherence = coherence is not None and not texture_allowed
    if shift >= settings.shift_fail_px or (check_coherence and coherence < settings.min_edge_coherence - 0.12):
        return "FAIL_DRIFT"
    if shift >= settings.shift_warn_px or (check_coherence and coherence < settings.min_edge_coherence):
        return "WARN_DRIFT"
    return "LOCKED_EXACT" if expected_locked and master_diff == 0 else "PASS"


def _roi_diffs_and_locks(images, norm_rois, rect) -> tuple[bool, int, float, int | None]:
    x, y, w, h = rect
    cand_max_diff = 0
    cand_sum_diff = 0
    any_locked = False
    has_master = images.master is not None
    locked_master_max = 0
    all_master_max = 0
    for y0 in range(y, y + h, _DRIFT_STRIP_ROWS):
        y1 = min(y + h, y0 + _DRIFT_STRIP_ROWS)
        base_s = images.base[y0:y1, x:x + w].astype(np.int16)
        cand_diff_s = np.abs(images.candidate[y0:y1, x:x + w].astype(np.int16) - base_s)
        cand_max_diff = max(cand_max_diff, int(cand_diff_s.max()))
        cand_sum_diff += int(np.sum(cand_diff_s, dtype=np.int64))
        locked_s = _roi_locked_box(norm_rois, x, y0, w, y1 - y0)
        strip_locked = bool(np.any(locked_s))
        any_locked = any_locked or strip_locked
        if has_master:
            diff_s = np.abs(images.master[y0:y1, x:x + w].astype(np.int16) - base_s)
            all_master_max = max(all_master_max, int(diff_s.max()))
            if strip_locked:
                locked_master_max = max(locked_master_max, int(diff_s[locked_s].max()))
    master_diff = (locked_master_max if any_locked else all_master_max) if has_master else None
    cand_mean_diff = float(cand_sum_diff / (w * h * 3))
    return any_locked, cand_max_diff, cand_mean_diff, master_diff


def _roi_coherence_strips(images, rect, search_radius: int) -> float | None:
    x, y, w, h = rect
    height, width = images.base.shape[:2]
    pad = search_radius + 1
    sy0, sy1 = max(0, y - pad), min(height, y + h + pad)
    sx0, sx1 = max(0, x - pad), min(width, x + w + pad)
    coh_sum = 0.0
    coh_count = 0
    for y0 in range(y, y + h, _DRIFT_STRIP_ROWS):
        y1 = min(y + h, y0 + _DRIFT_STRIP_ROWS)
        wy0, wy1 = max(sy0, y0 - 1), min(sy1, y1 + 1)
        gx_r, gy_r, mag_r = _gradients(_luminance(images.base[wy0:wy1, sx0:sx1]))
        gx_c, gy_c, mag_c = _gradients(_luminance(images.candidate[wy0:wy1, sx0:sx1]))
        sl = np.s_[y0 - wy0:y1 - wy0, x - sx0:x + w - sx0]
        edge_mask = mag_r[sl] > 15.0
        if np.any(edge_mask):
            dot = gx_r[sl][edge_mask] * gx_c[sl][edge_mask] + gy_r[sl][edge_mask] * gy_c[sl][edge_mask]
            denom = mag_r[sl][edge_mask] * mag_c[sl][edge_mask] + 1e-6
            coh_sum += float(np.sum(np.clip(dot / denom, 0.0, 1.0), dtype=np.float64))
            coh_count += int(np.count_nonzero(edge_mask))
    return float(coh_sum / coh_count) if coh_count > 0 else None


def _roi_ref_mean_and_var(base: np.ndarray, rect) -> tuple[np.float32, float]:
    x, y, w, h = rect
    total_px = float(w * h)
    sum_r = 0.0
    for y0 in range(y, y + h, _DRIFT_STRIP_ROWS):
        y1 = min(y + h, y0 + _DRIFT_STRIP_ROWS)
        sum_r += float(np.sum(_luminance(base[y0:y1, x:x + w]), dtype=np.float64))
    mean_r = np.float32(sum_r / total_px)
    var_r_sum = 0.0
    for y0 in range(y, y + h, _DRIFT_STRIP_ROWS):
        y1 = min(y + h, y0 + _DRIFT_STRIP_ROWS)
        pr_zm_s = _luminance(base[y0:y1, x:x + w]) - mean_r
        var_r_sum += float(np.sum(pr_zm_s * pr_zm_s, dtype=np.float64))
    return mean_r, var_r_sum / total_px


def _accumulate_strip_cand_means(cand_s, cy0: int, rect, bounds, sum_c) -> None:
    _, y, w, h = rect
    cy1 = cy0 + cand_s.shape[0]
    dy_min, dy_max, dx_min, dx_max = bounds
    span_w = w + dx_max - dx_min
    row_prefix = np.zeros((cy1 - cy0, span_w + 1), dtype=np.float64)
    np.cumsum(cand_s, axis=1, dtype=np.float64, out=row_prefix[:, 1:])
    for dx in range(dx_min, dx_max + 1):
        c_start = dx - dx_min
        row_sums = row_prefix[:, c_start + w] - row_prefix[:, c_start]
        for dy in range(dy_min, dy_max + 1):
            ov0, ov1 = max(cy0, y + dy), min(cy1, y + h + dy)
            if ov0 < ov1:
                sum_c[(dy, dx)] += float(np.sum(row_sums[ov0 - cy0:ov1 - cy0], dtype=np.float64))


def _roi_cand_shift_means(images, rect, bounds) -> dict[tuple[int, int], float]:
    x, y, w, h = rect
    dy_min, dy_max, dx_min, dx_max = bounds
    total_px = float(w * h)
    sum_c = {(dy, dx): 0.0 for dy in range(dy_min, dy_max + 1) for dx in range(dx_min, dx_max + 1)}
    for cy0 in range(y + dy_min, y + h + dy_max, _DRIFT_STRIP_ROWS):
        cy1 = min(y + h + dy_max, cy0 + _DRIFT_STRIP_ROWS)
        cand_s = _luminance(images.candidate[cy0:cy1, x + dx_min:x + w + dx_max])
        _accumulate_strip_cand_means(cand_s, cy0, rect, bounds, sum_c)
    return {key: val / total_px for key, val in sum_c.items()}


def _roi_ssd_zero(images, rect, mean_r: np.float32, mean_c0: np.float32) -> float:
    x, y, w, h = rect
    ssd_zero_sum = 0.0
    for y0 in range(y, y + h, _DRIFT_STRIP_ROWS):
        y1 = min(y + h, y0 + _DRIFT_STRIP_ROWS)
        pr_zm_s = _luminance(images.base[y0:y1, x:x + w]) - mean_r
        pc0_zm_s = _luminance(images.candidate[y0:y1, x:x + w]) - mean_c0
        diff0_s = pr_zm_s - pc0_zm_s
        ssd_zero_sum += float(np.sum(diff0_s * diff0_s, dtype=np.float64))
    return ssd_zero_sum / float(w * h)


def _accumulate_strip_shift_ssd(pr_zm_s, cand_pad_s, bounds, mean_c, ssd_sums) -> None:
    dy_min, dy_max, dx_min, dx_max = bounds
    strip_h, w = pr_zm_s.shape
    for dy in range(dy_min, dy_max + 1):
        oy0 = dy - dy_min
        for dx in range(dx_min, dx_max + 1):
            if dx == 0 and dy == 0:
                continue
            ox0 = dx - dx_min
            pc_zm_s = cand_pad_s[oy0:oy0 + strip_h, ox0:ox0 + w] - np.float32(mean_c[(dy, dx)])
            diff_s = pr_zm_s - pc_zm_s
            ssd_sums[(dy, dx)] += float(np.sum(diff_s * diff_s, dtype=np.float64))


def _best_roi_shift(ssd_sums, total_px: float, ssd_zero: float, bounds) -> tuple[int, int, float]:
    dy_min, dy_max, dx_min, dx_max = bounds
    best_dx, best_dy, best_ssd = 0, 0, ssd_zero
    for dy in range(dy_min, dy_max + 1):
        for dx in range(dx_min, dx_max + 1):
            if dx == 0 and dy == 0:
                continue
            ssd = ssd_sums[(dy, dx)] / total_px
            if ssd < best_ssd:
                best_ssd = ssd
                best_dx, best_dy = dx, dy
    if best_ssd > ssd_zero * 0.80 or (ssd_zero - best_ssd) < 4.0:
        return 0, 0, 0.0
    return best_dx, best_dy, float(1.0 - (best_ssd / max(ssd_zero, 1e-6)))


def _roi_patch_shift_strips(images, rect, search_radius: int) -> tuple[int, int, float]:
    x, y, w, h = rect
    mean_r, var_r = _roi_ref_mean_and_var(images.base, rect)
    if var_r < 18.0:
        return 0, 0, 0.0

    height, width = images.base.shape[:2]
    dy_min, dy_max = max(-search_radius, -y), min(search_radius, height - (y + h))
    dx_min, dx_max = max(-search_radius, -x), min(search_radius, width - (x + w))
    bounds = (dy_min, dy_max, dx_min, dx_max)
    mean_c = _roi_cand_shift_means(images, rect, bounds)
    ssd_zero = _roi_ssd_zero(images, rect, mean_r, np.float32(mean_c[(0, 0)]))

    ssd_sums = {
        (dy, dx): 0.0
        for dy in range(dy_min, dy_max + 1)
        for dx in range(dx_min, dx_max + 1)
        if not (dx == 0 and dy == 0)
    }
    for y0 in range(y, y + h, _DRIFT_STRIP_ROWS):
        y1 = min(y + h, y0 + _DRIFT_STRIP_ROWS)
        pr_zm_s = _luminance(images.base[y0:y1, x:x + w]) - mean_r
        cand_pad_s = _luminance(images.candidate[y0 + dy_min:y1 + dy_max, x + dx_min:x + w + dx_max])
        _accumulate_strip_shift_ssd(pr_zm_s, cand_pad_s, bounds, mean_c, ssd_sums)

    return _best_roi_shift(ssd_sums, float(w * h), ssd_zero, bounds)


def _measure_roi_strips(images, rect, search_radius: int) -> tuple[int, int, float, float | None]:
    # Strip float64 reductions can cross configurable float32 verdict boundaries.
    # Keep the reference measurement until bounded reductions preserve its order.
    x, y, w, h = rect
    window = images.make_window(y, x, y + h, x + w, search_radius)
    return window.measure((y, x, y + h, x + w), search_radius)


def _screen_roi(images, roi, norm_rois, settings):
    rect = roi["rect"]
    x, y, w, h = rect
    if w * h <= _ROI_SCREEN_STRIP_THRESHOLD:
        window = images.make_window(y, x, y + h, x + w, settings.search_radius)
        dx, dy, improvement, coherence = window.measure((y, x, y + h, x + w), settings.search_radius)
    else:
        dx, dy, improvement, coherence = _measure_roi_strips(images, rect, settings.search_radius)
    shift = round(float(np.hypot(dx, dy)), 3)
    expected_locked, cand_max_diff, cand_mean_diff, master_diff = _roi_diffs_and_locks(
        images, norm_rois, rect
    )
    texture_allowed = (
        roi["policy"] == "texture_allowed" and roi["override"] != "lock"
    ) or roi["override"] == "unlock"
    status = _roi_status(expected_locked, master_diff, shift, coherence, texture_allowed, settings)
    return {
        "id": roi["id"], "kind": roi["kind"], "role": classify_roi_role(roi["kind"]),
        "policy": roi["policy"], "override": roi["override"], "rect": roi["rect"],
        "expected_locked": expected_locked, "status": status, "candidate_shift_px": shift,
        "candidate_shift_vec": [dx, dy], "candidate_shift_improvement": round(improvement, 3),
        "candidate_edge_coherence": round(coherence, 4) if coherence is not None else None,
        "candidate_max_abs_diff": cand_max_diff,
        "candidate_mean_abs_diff": round(cand_mean_diff, 3),
        "master_max_abs_diff": master_diff,
    }


def _overall_verdict(blocks, roi_reports, mismatches, has_master, settings):
    statuses = {report["status"] for report in roi_reports}
    max_shift = blocks["max_block_shift_px"]
    if mismatches or max_shift >= settings.shift_fail_px or statuses & {"LOCK_VIOLATION", "FAIL_DRIFT"}:
        return "FAIL"
    if max_shift >= settings.shift_warn_px or "WARN_DRIFT" in statuses:
        return "WARN"
    if blocks["blocks_flagged"] > 0 and not has_master:
        return "WARN"
    return "PASS"


def _validate_drift_inputs(base, candidate, master, protected):
    base_rgb = _rgb(base, "base")
    cand_rgb = _rgb(candidate, "candidate")
    if base_rgb.shape != cand_rgb.shape:
        raise ValueError(
            "base and candidate must have identical dimensions; equal dimensions never excuse internal drift"
        )
    shape = base_rgb.shape[:2]
    master_rgb = _rgb(master, "master") if master is not None else None
    if master_rgb is not None and master_rgb.shape != base_rgb.shape:
        raise ValueError("master must have identical dimensions to base")
    prot_mask = _validate_optional_mask(protected, shape, "protected")
    return _DriftImages(base_rgb, cand_rgb, master_rgb, prot_mask), shape


def screen_internal_drift(
    base: np.ndarray,
    candidate: np.ndarray,
    *,
    rois: Sequence[dict[str, Any]] = (),
    protected: np.ndarray | None = None,
    master: np.ndarray | None = None,
    block_size: int = 32,
    search_radius: int = 4,
    shift_warn_px: float = 1.5,
    shift_fail_px: float = 2.5,
    min_edge_coherence: float = 0.80,
    include_drift_guard_mask: bool = True,
    include_block_screening: bool = True,
    lock_from_rois: bool = False,
) -> dict[str, Any]:
    """Screen aligned candidate/master passes for internal spatial drift and exact-lock violations."""
    settings = _DriftSettings(block_size, search_radius, shift_warn_px, shift_fail_px, min_edge_coherence)
    images, shape = _validate_drift_inputs(base, candidate, master, protected)
    height, width = shape
    norm_rois = validate_rois(rois, shape)
    if include_block_screening:
        blocks = _screen_blocks(
            images, norm_rois, settings,
            include_drift_guard_mask=include_drift_guard_mask, lock_from_rois=lock_from_rois,
        )
    else:
        blocks = {
            "blocks_evaluated": 0,
            "blocks_flagged": 0,
            "max_block_shift_px": 0.0,
            "min_block_coherence": None,
        }
    mismatches = _locked_mismatches(images, norm_rois, lock_from_rois=lock_from_rois)
    roi_reports = [_screen_roi(images, roi, norm_rois, settings) for roi in norm_rois]
    verdict = _overall_verdict(blocks, roi_reports, mismatches, images.master is not None, settings)
    blocks["max_block_shift_px"] = round(blocks["max_block_shift_px"], 3)
    return {
        "schema_version": 1,
        "dimensions": [width, height],
        "overall_verdict": verdict,
        **blocks,
        "locked_pixel_mismatches": mismatches,
        "roi_reports": roi_reports,
        "semantic_proof": False,
        "heuristic_limitations": [
            "Block correlation and Sobel edge coherence detect geometric/gradient mismatch only.",
            "They do not verify OCR readability, facial identity equivalence, or semantic object realism.",
        ],
    }
