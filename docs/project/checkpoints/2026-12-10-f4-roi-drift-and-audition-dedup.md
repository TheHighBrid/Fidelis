# ROI-only F4 drift screening & single-case audition metric deduplication · 2026-12-10

Parent task: `F13` / `MEL-66` (follow-up to PR `#173` `4c9616b`).  
Base commit: `4c9616b` (`origin/main`, PR `#173`).  
Branch: `work/f13-f4-roi-drift-fastpath`.

## 1. Changes made

- **`fidelis/postprocess/roi_protection.py`**:
  - Added `include_block_screening: bool = True` to `screen_internal_drift(...)`. When `False`, skips `_screen_blocks(...)` and constructs the zeroed block summary (`blocks_evaluated: 0`, `blocks_flagged: 0`, `max_block_shift_px: 0.0`, `min_block_coherence: None`, no `drift_guard_mask`) while continuing to evaluate `_locked_mismatches(...)`, `roi_reports`, and `_overall_verdict(...)`.
- **`fidelis/eval/material_metrics.py`**:
  - Updated `_hardware_drift(...)` to call `screen_internal_drift(..., include_drift_guard_mask=False, include_block_screening=False)`, avoiding the unused full-frame `float32` `drift_guard_mask` allocation and full-frame `_screen_blocks` correlation scan because `_measure_hardware(...)` only reads `locked_pixel_mismatches` and `roi_reports`.
- **`fidelis/eval/pipeline_metrics.py` & `fidelis/studio/audition.py`**:
  - Added `_reusable_scale_matched(...)` in `fidelis/eval/pipeline_metrics.py` so `measure_pipeline_metrics(..., scale_matched_metrics=...)` reuses a complete precomputed `measure_scale_matched_metrics` result without re-running `F2 + F3 + F4`.
  - Updated `_run_single_case_audition(...)` (`fidelis/studio/audition.py`) to pass `scale_matched_metrics=detail_metrics` into `measure_pipeline_metrics(...)` and reuse `detail_metrics["oversharpening_restraint"]` for `raw_os` when `apply_texture_guard=False`.
- **`tests/test_bounded_composition_drift.py`, `tests/test_model_audition.py`, `tests/test_pipeline_reference_routing.py`**:
  - Added `test_roi_only_drift_screening_and_hardware_faithfulness_skip_full_frame_blocks_and_guard`, `test_single_case_audition_reuses_detail_metrics_without_double_evaluation`, and `test_precomputed_scale_matched_metrics_reused_when_complete`.

## 2. Verification & measured Apple M1 (`8 GB` RAM) probes

- `/usr/bin/time -l` `16.78 MP` (`4096×4096`, `128×128` `hardware` ROI) `measure_fabric_hardware_faithfulness(...)`:
  - Baseline (`origin/main` `4c9616b`): `15.29 s` real (`15.90 s` user, `0.50 s` sys), `186,433,536` B max RSS, `160,645,960` B (`153.2 MiB`) peak memory footprint, `0` swaps.
  - Branch (`work/f13-f4-roi-drift-fastpath`): **`0.48 s` real** (`1.72 s` user, `0.28 s` sys, **`31.9x` speedup**, `-96.9%` wall time), `181,485,568` B max RSS, `146,621,232` B (`139.8 MiB`) peak memory footprint, `0` swaps, identical output (`True 0.0`).
- `/usr/bin/time -l` `23.04 MP` (`4800×4800`, `1200×1200` `fabric` ROI) single-case `run_model_vs_bicubic_audition(..., generate_html=False)`:
  - Baseline (`origin/main` `4c9616b`): `73.89 s` real (`53.44 s` user, `6.76 s` sys), `943,439,872` B max RSS, `971,277,824` B (`926.3 MiB`) peak memory footprint, `2,678,611` page reclaims, `0` swaps.
  - Branch (`work/f13-f4-roi-drift-fastpath`): **`55.01 s` real** (`48.06 s` user, `4.03 s` sys, **`-25.6%` wall time**), `953,188,352` B max RSS, `970,212,864` B (`925.3 MiB`) peak memory footprint, `1,569,801` page reclaims (`-41.4%`), `0` swaps, identical output (`FAIL 1.232088`).
- Full local verification suite (`NO_PROXY=127.0.0.1,localhost`):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`717` ran (`136.344 s`), `OK (skipped=1)`**.
  - `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149 passed` (`94.70 s`)**.
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`, `tests/test-vosr-sweep.sh`, `tests/test-cli-model-selection.sh`, `tests/test-photo-candidate-installer.sh`, `tests/test-photo-candidate-benchmark.sh`, `tests/test-fidelity-metrics.sh`, `tests/test-detect-drift.sh`: **all passed**.
  - Node syntax & DOM/contract checks (`editor.js`, `inspection.js`, `review-ui.js`, `test-studio-interactions.cjs` `8/8`, `review-ui.cjs` `1/1`, `test_browser_acceptance_report.mjs` `13/13`, `native-inspection-ui.cjs fidelis/studio/studio.html`), `json.tool docs/project/backlog.json`, and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `14 GiB` free on `/System/Volumes/Data`, `/Users/tyf12/melato-corpus` absent on disk, `torch_importable: false`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent).
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge PR for `work/f13-f4-roi-drift-fastpath` once CI passes, then resolve owner/external `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) and external SDXL GPU / mobile touch / blind review gates.
