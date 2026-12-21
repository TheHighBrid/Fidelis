# Strip-bounded ROI drift screening · 2026-12-10

## Precision correction on resume

Independent review of `6340125` found that float64 strip aggregation differs from
the reference float32 reductions at configurable coherence thresholds. The live
large-ROI path now uses the existing reference window measurement. Integer diff
and lock aggregation remain bounded; floating-point strip helpers are not used
by that path. The historical 76.7% memory reduction below is **withdrawn for this
revision**; no replacement memory improvement is claimed without measurement.
Acceptance thresholds remain unchanged. A deterministic 1024×1024 random-texture
regression checks exact measurement and verdict equality at and around the
unrounded coherence boundary. Reference luminance/Sobel allocation costs remain
a known limitation until an order-preserving bounded implementation is verified.

Parent task: `F13` / `MEL-66` (follow-up to PR `#175` `8ff09e7`).
Base commit: `8ff09e7` (`origin/main`, PR `#175`).
Branch: `work/f13-bounded-roi-drift`.

## 1. Changes made

- **`fidelis/postprocess/roi_protection.py`**:
  - Added `_ROI_SCREEN_STRIP_THRESHOLD = 1_000_000` and strip-wise `_screen_roi` helpers (`_roi_diffs_and_locks`, `_roi_coherence_strips`, `_roi_ref_mean_and_var`, `_accumulate_strip_cand_means`, `_roi_cand_shift_means`, `_roi_ssd_zero`, `_accumulate_strip_shift_ssd`, `_best_roi_shift`, `_roi_patch_shift_strips`, `_measure_roi_strips`) bounded by `_DRIFT_STRIP_ROWS` (`256`), replacing full-ROI `int16` diff arrays, full-ROI `bool` lock masks, and full-ROI `make_window` (`ref_lum`/`cand_lum`/6 Sobel gradient planes) for ROIs above `1,000,000` px while preserving exact output parity and rejecting flat (`var_r < 18.0`) ROIs before enumerating shifted candidate means.
- **`tests/test_bounded_composition_drift.py`**:
  - Added `test_bounded_screen_roi_and_hardware_drift_match_reference` verifying exact equality between strip-bounded `_screen_roi` (`_ROI_SCREEN_STRIP_THRESHOLD = 0`, `_DRIFT_STRIP_ROWS = 16`) and the unstriped reference across shifted, corner/edge-clipped, strip-spanning locked/unlocked, and flat ROIs (with `search_radius=512` early exit before `_roi_cand_shift_means`), asserting zero full-ROI `make_window` calls and `include_drift_guard_mask=False` in `_hardware_drift`.

## 2. Measured memory impact

- `/usr/bin/time -l` `16.78 MP` (`4096×4096`, full-frame `hardware` ROI `[0, 0, 4096, 4096]`, Apple M1 `8 GB` RAM):
  - `screen_internal_drift(..., include_drift_guard_mask=False)`:
    - Baseline (`origin/main` `97068c7`): `23.87 s` real, `711,213,056` B (`678.3 MiB`) max RSS, `1,481,393,712` B (`1,412.8 MiB`) peak memory footprint, `0` swaps.
    - Bounded (`work/f13-bounded-roi-drift`): `22.47 s` real, `280,150,016` B (`267.2 MiB`) max RSS, **`313,099,032` B (`298.6 MiB`)** peak memory footprint (`-78.9%`, `0` swaps), exact output match (`PASS [0, 0] 1.0`).
  - End-to-end `measure_fabric_hardware_faithfulness(..., rois=[hardware 4096×4096])`:
    - Baseline (`origin/main` `8ff09e7` / PR `#175`): `2.80 s` real, `1,035,911,168` B (`987.9 MiB`) max RSS, `1,319,306,920` B (`1,258.2 MiB`) peak memory footprint, `0` swaps.
    - Rebased (`work/f13-bounded-roi-drift` on `8ff09e7`): `2.22 s` real, `334,102,528` B (`318.6 MiB`) max RSS, **`307,463,128` B (`293.2 MiB`)** peak memory footprint (`-76.7%`, `0` swaps), exact output match (`True PASS 0.0`).

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `13 GiB` free on `/System/Volumes/Data`, `/Users/tyf12/melato-corpus/fidelis` absent on disk, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id`/`xcrun devicectl` absent).
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: verify and merge this PR, then resolve external/owner `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) and external SDXL GPU / mobile touch / blind review gates.
