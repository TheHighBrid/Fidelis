# Single-pass F3 contour excursion zero-plateau shortcut & active-row bounding · 2026-12-10

Parent task: `F13` / `MEL-66` (follow-up to PR `#171` `3ff81e2`).  
Base commit: `3ff81e2` (`origin/main`, PR `#171`).  
Branch: `work/f13-contour-excursion-fastpath`.

## 1. Changes made

- **`fidelis/eval/texture_metrics.py`**:
  - Added a single-pass zero-plateau and boundary-index shortcut in `_contour_excursion` / `_contour_excursion_bounded`: tracks `zero_count` and `min_pos` during the initial `_excursion_strips` scan, returning `0.0` directly when `zero_count > k1`, interpolating `_percentile_lerp_f32(0.0, min_pos, idx)` when `k0 == zero_count - 1 and k1 == zero_count`, returning `min_pos` when `min_pos == hi_val`, and seeding `_solve_single_percentile` at `[min_pos, hi_val]` otherwise — avoiding 7+ redundant full-image `cv2.dilate`/`cv2.erode` passes on `> _MAX_PERCENTILE_SAMPLES` contour bands.
  - Bounded `_excursion_strips` per strip to the active row span `[r0, r1)` where `contour_band[y0:y1]` has at least one `True` pixel (keeping `_SOBEL_MORPHO_PAD = 4 >= 2` vertical padding around `r0..r1` for `kernel5` parity).
  - Extracted `_dilate_contour_strips` from `_populate_contour_band` (keeping all functions `<= 49` lines) and skipped `cv2.dilate` / padded ROI mask allocations on strips where `roi_s` or `core_pad` has no active pixels.
- **`tests/test_detail_metrics.py`**:
  - Added `test_contour_excursion_single_pass_zero_plateau_and_active_row_parity` covering single-pass `p95 == 0.0` (`calls == 1`), the `k0 == zero_count - 1 / k1 == zero_count` interpolation boundary, dense overshoot parity with sparse active rows, and scoped-ROI `_populate_contour_band` strip parity.

## 2. Verification & measured impact

- `16.78 MP` (`4096×4096`, `5,767,168` contour pixels) `_contour_excursion` probe on Apple M1 (`8 GB` RAM):
  - `0.105 s` vs `0.261 s` (`2.49x` speedup vs multi-pass `_solve_single_percentile`), with exact tuple equality `res_new == res_old` (`(0.00014045021750710228, 0.0, 2.8090043501420453e-05)`).
- Full verification (`NO_PROXY=127.0.0.1,localhost`):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`713` ran, `OK (skipped=1)`** (`139.582 s`).
  - `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149 passed`** (`91.59 s`).
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`, `tests/test-vosr-sweep.sh`: **all passed**.
  - Node syntax & DOM/contract checks (`editor.js`, `inspection.js`, `review-ui.js`, `test-studio-interactions.cjs` `8/8`, `review-ui.cjs`, `test_browser_acceptance_report.mjs` `13/13`, `native-inspection-ui.cjs fidelis/studio/studio.html`) and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `30 GiB` free on `/System/Volumes/Data`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent).
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge this PR once CI checks pass, then resolve external/owner `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) and external SDXL GPU / mobile touch gates.
