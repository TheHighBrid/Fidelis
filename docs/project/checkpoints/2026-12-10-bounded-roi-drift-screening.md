# Strip-bounded ROI drift screening & `_hardware_drift` guard-mask bypass · 2026-12-10

Parent task: `F13` / `MEL-66` (follow-up to PR `#173` `4c9616b`).  
Base commit: `4c9616b` (`origin/main`, PR `#173`).  
Branch: `work/f13-bounded-roi-drift`.

## 1. Changes made

- **`fidelis/eval/material_metrics.py`**:
  - Updated `_hardware_drift` to pass `include_drift_guard_mask=False` to `screen_internal_drift(...)`, eliminating an unused full-frame `float32` `drift_guard_mask` allocation whenever `hardware`/`seam` ROIs are evaluated.
- **`fidelis/postprocess/roi_protection.py`**:
  - Added `_ROI_SCREEN_STRIP_THRESHOLD = 1_000_000` and strip-wise `_screen_roi` helpers (`_roi_diffs_and_locks`, `_roi_coherence_strips`, `_roi_ref_mean_and_var`, `_roi_cand_shift_means`, `_roi_ssd_zero`, `_roi_patch_shift_strips`, `_measure_roi_strips`) bounded by `_DRIFT_STRIP_ROWS` (`256`), replacing full-ROI `int16` diff arrays, full-ROI `bool` lock masks, and full-ROI `make_window` (`ref_lum`/`cand_lum`/6 Sobel gradient planes) for ROIs above `1,000,000` px while preserving exact output parity and rejecting flat (`var_r < 18.0`) ROIs before enumerating shifted candidate means.
- **`tests/test_bounded_composition_drift.py`**:
  - Added `test_bounded_screen_roi_and_hardware_drift_match_reference` verifying exact equality between strip-bounded `_screen_roi` (`_ROI_SCREEN_STRIP_THRESHOLD = 0`, `_DRIFT_STRIP_ROWS = 16`) and the unstriped reference across shifted, corner/edge-clipped, strip-spanning locked/unlocked, and flat ROIs, asserting zero full-ROI `make_window` calls and `include_drift_guard_mask=False` in `_hardware_drift`.

## 2. Measured memory impact

- `/usr/bin/time -l` `16.78 MP` (`4096×4096`, full-frame `hardware` ROI `[0, 0, 4096, 4096]`, Apple M1 `8 GB` RAM):
  - `screen_internal_drift(..., include_drift_guard_mask=False)`:
    - Baseline (`origin/main` `97068c7`): `23.87 s` real, `711,213,056` B (`678.3 MiB`) max RSS, `1,481,393,712` B (`1,412.8 MiB`) peak memory footprint, `0` swaps.
    - Bounded (`work/f13-bounded-roi-drift`): `22.47 s` real, `280,150,016` B (`267.2 MiB`) max RSS, **`313,099,032` B (`298.6 MiB`)** peak memory footprint (`-78.9%`, `0` swaps), exact output match (`PASS [0, 0] 1.0`).
  - End-to-end `measure_fabric_hardware_faithfulness(..., rois=[hardware 4096×4096])`:
    - Baseline (`origin/main` `4c9616b` / PR `#173`): `16.60 s` real, `1,004,945,408` B (`958.4 MiB`) max RSS, `1,535,821,672` B (`1,464.7 MiB`) peak memory footprint, `0` swaps.
    - Combined (`work/f13-bounded-roi-drift` on `4c9616b`): `16.51 s` real, `347,258,880` B (`331.2 MiB`) max RSS, **`340,247,536` B (`324.5 MiB`)** peak memory footprint (`-77.8%`, `0` swaps), exact output match (`True PASS 0.0`).

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `13 GiB` free on `/System/Volumes/Data`, `/Users/tyf12/melato-corpus/fidelis` absent on disk, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id`/`xcrun devicectl` absent).
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: verify and merge this PR, then resolve external/owner `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) and external SDXL GPU / mobile touch / blind review gates.
