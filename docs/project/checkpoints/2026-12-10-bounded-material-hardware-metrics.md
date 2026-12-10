# Strip-bounded F4 hardware overshoot & locked-mismatch evaluation · 2026-12-10

Parent task: `F13` / `MEL-66` (follow-up to PR `#172` `97068c7`).  
Base commit: `97068c7` (`origin/main`, PR `#172`).  
Branch: `work/f13-bounded-material-hardware-metrics`.

## 1. Changes made

- **`fidelis/eval/material_metrics.py`**:
  - Added strip-wise `_hardware_roi_overshoot` (`_STRIP_ROWS = 256` with `2`-pixel vertical kernel padding around `sy0..sy1`) using `_fill_bt709_luminance` and `np.float32(0.0)` overshoot/undershoot clamping, replacing full-ROI `_bt709_luminance` (`yc_roi`, `y_bic_pad`), full-ROI `cv2.dilate`/`cv2.erode` buffers, and `float64` promotion in `_hardware_report` (and removing the unused `_bt709_luminance` import).
  - Updated `_locked_mismatches_without_rois` to convert `protected` slices to `float32` per `_STRIP_ROWS` strip (`np.asarray(prot_arr[y0:y1], dtype=np.float32) == 1.0`) instead of allocating a full-frame `float32` array up front for non-`float32` protection masks.
- **`tests/test_bounded_composition_drift.py`**:
  - Added `test_bounded_hardware_overshoot_and_locked_mismatches_match_reference` verifying exact parity across full-image and border-clipped ROIs with `patch.object(material_metrics, "_STRIP_ROWS", 16)` and asserting zero full-frame `float32` `asarray` allocations in `_locked_mismatches_without_rois`.

## 2. Verification & measured memory impact

- `/usr/bin/time -l` `16.78 MP` (`4096×4096`, `uint8` `protected` mask + full-frame `hardware` ROI, Apple M1 `8 GB` RAM):
  - Baseline (`origin/main` `3ff81e2`): `1.44 s` real, `651,182,080` B (`621.0 MiB`) max RSS, `687,654,088` B (`655.8 MiB`) peak memory footprint, `0` swaps.
  - Branch (`work/f13-bounded-material-hardware-metrics`): `1.05 s` real, `262,815,744` B (`250.6 MiB`) max RSS, **`228,295,544` B (`217.7 MiB`)** peak memory footprint (`-66.8%`, `0` swaps) with identical outputs (`10000 3.999992 0.0`).
- Rebased cleanly onto `origin/main` (`97068c7`, PR `#172` merged) and verified (`NO_PROXY=127.0.0.1,localhost`):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`714` ran, `OK (skipped=1)`**.
  - `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149 passed`**.
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`, `tests/test-vosr-sweep.sh`: **all passed**.
  - `tests/test-browser-acceptance.sh` (`Google Chrome 159.0.8154.59` CDP on `darwin arm64`, `1440×900` + `390×844` touch emulation): **`acceptance_passed: true`**, `observed_defects: []`.
  - Node syntax & DOM/contract checks (`editor.js`, `inspection.js`, `review-ui.js`, `test-studio-interactions.cjs` `8/8`, `review-ui.cjs`, `test_browser_acceptance_report.mjs` `13/13`, `native-inspection-ui.cjs fidelis/studio/studio.html`), `json.tool docs/project/backlog.json`, and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `28 GiB` free on `/System/Volumes/Data`, `/Users/tyf12/melato-corpus` absent on disk, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id`/`xcrun devicectl` absent).
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge this PR once CI checks pass, then resolve external/owner `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) and external SDXL GPU / mobile touch / blind review gates.
