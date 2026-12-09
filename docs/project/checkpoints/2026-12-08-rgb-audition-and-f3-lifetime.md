# Zero-copy RGB single-case audition & sequential F3 luminance lifetimes · 2026-12-08

Parent task: `F13` / `MEL-66` (follow-up to PR `#170` `9fadda8`).  
Base commit: `9fadda8` (`origin/main`, PR `#170`).  
Branch: `work/f13-rgb-audition-charmeuse`.

## 1. Changes made

- **`fidelis/studio/audition.py`**:
  - Updated `_run_single_case_audition` to pass `src`, `result.image`, and `bicubic_bgr=bicubic_rgb` with `input_color_order="rgb"` to `measure_pipeline_metrics`, eliminating two redundant full-frame `[:, :, ::-1]` BGR/RGB copies (carried forward from closed PR `#169`).
- **`fidelis/eval/texture_metrics.py`**:
  - Tightened luminance-plane lifetimes in `measure_oversharpening_restraint` so `y_cand` is allocated only after `_populate_contour_band(y_bic, ...)` and `_highpass_statistics(y_bic, ...)` complete, and `y_bic` is closed and released immediately after `_contour_excursion(y_cand, y_bic, ...)` before `_highpass_statistics(y_cand, ...)` allocates `hp` + `spectral_memory` FFT scratch (bounding concurrent `_float32_plane` count to at most `2` during `hp` / FFT stages).
- **`tests/test_detail_metrics.py` & `tests/test_model_audition.py`**:
  - Added flat-image `any_core == False` check and concurrent `_float32_plane` bound check (`<= 2`) in `test_bounded_bool_plane_and_plateau_percentile_parity`.
  - Added `test_single_case_audition_passes_rgb_without_bgr_reversal` verifying `input_color_order="rgb"` and contiguous positive channel strides.

## 2. Verification & measured memory impact

- `/usr/bin/time -l` `100 MP` (`10000×10000` full-frame `measure_interior_texture_retention` + `measure_oversharpening_restraint` on memmap-backed `uint8` inputs, Apple M1 `8 GB` RAM):
  - `40.88 s` real, `1,675,083,776` B (`1.56 GiB`) max RSS, **`232,507,384` B (`221.7 MiB`)** peak memory footprint (`0` swaps; `-85.3%` vs `1,580,862,440` B / `1,507.6 MiB` on `7aa8d0c`).
- `/usr/bin/time -l` `23.04 MP` (`1200×1200 → 4800×4800`, `fabric` `[400, 400, 1600, 1600]` + `seam` `[100, 100, 150, 150]`) `run_model_vs_bicubic_audition(..., generate_html=True)`:
  - `107.73 s` real, `1,242,349,568` B (`1.16 GiB`) max RSS, **`1,054,754,568` B (`1,005.9 MiB`)** peak memory footprint (`0` swaps).
- Full verification (`NO_PROXY=127.0.0.1,localhost`):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`712/712` passed** (`168.155 s`).
  - `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149/149` passed** (`83.46 s`).
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`, `tests/test-vosr-sweep.sh`: **all passed**.
  - Node syntax & DOM/contract checks (`editor.js`, `inspection.js`, `review-ui.js`, `test-studio-interactions.cjs` + `review-ui.cjs` + `test_browser_acceptance_report.mjs` `22/22`, `native-inspection-ui.cjs studio.html`) and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `~20.8 GiB` free on `/System/Volumes/Data`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent). `tex_charmeuse_satin` (`646.5 MP`, `~10.35 GiB` tiler memmaps + `~5.17 GiB` `spectral_memory` FFT scratch + ~`45–50 min` NCNN runtime) remains deferred without dedicated scratch headroom or raw-checkpointing disabled.
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge this PR once CI checks pass, then run `tex_charmeuse_satin` (`646.5 MP`) if disk headroom permits or resolve external/owner `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) and external SDXL GPU / mobile touch gates.
