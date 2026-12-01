# Strip-streaming `RestorationRunner`, `compose_regions` & plateau-safe ROI protection · 2026-12-01

Parent task: `F13` / `MEL-66` (strip-streaming follow-up to PR `#163`, `#164`).  
Base commit: `fc0009e` (`origin/main`, PR `#163`).  
Branch: `work/f13-bounded-runner-roi-20261201`.

## 1. Changes made

- **`fidelis/postprocess/regions.py`**:
  - Added `compose_regions_streaming(...)` and optional `strip_masks_fn` callback on `compose_regions(..., return_alpha=True, strip_masks_fn=None)` so strip callers compose linear-light sRGB 256-row strips directly into a preallocated `uint8`/`uint16` output buffer without materializing any full-frame `skin`, `hair`, `fabric`, `protected`, `confidence`, `edge_guard`, or `interior_texture` float32 planes.
- **`fidelis/postprocess/roi_protection.py`**:
  - Streamed ROI receipt calculation (`build_roi_guard_receipt` via `_collect_roi_receipt_stats`) and `_populate_roi_mask_planes` strip-by-strip (`_DRIFT_STRIP_ROWS = 256`) so explicit mask arrays are never allocated during receipt-only paths or skipped `include_masks` subsets.
  - Preserved `None` for absent optional masks in `build_roi_protection_masks` (`existing_protected`, `existing_edge_guard`) and `_validate_drift_inputs` (`protected`) via `_validate_optional_mask`, avoiding two full-frame `float32` zero-plane allocations when inputs are omitted (fixing PR #164's second Codex P2 finding).
  - Added bounded-sample 95th-percentile Sobel reference scaling (`_bounded_sobel_percentile_95` + `_resolve_sobel_plateau`) capped at `_MAX_PERCENTILE_SAMPLES = 1_000_000`, resolving PR #164's Codex P2 finding so uniform/flat-or-edge plateaus within the percentile bin never retain `~1` sample/pixel or exceed the sample cap.
  - Updated `screen_internal_drift(...)` (`lock_from_rois=False`) and strip-based block/mismatch helpers (`_DriftImages`, `_DriftWindow`, `_screen_blocks`, `_locked_mismatches`) to evaluate shifts, edge coherence, and exact lock mismatches from `norm_rois` strip-by-strip without requiring a full-frame `protected` float32 mask.
- **`fidelis/engine/restoration_runner.py`**:
  - Replaced full-frame mask/permitted/semantic allocation inside `_compose_guarded_streaming` / `_build_runner_strip_masks_fn` with on-demand 256-row strip mask synthesis fed into `compose_regions(..., return_alpha=False, strip_masks_fn=...)`, keeping preserve-only `base_4x` fast path and forwarding `include_drift_guard_mask` into `screen_internal_drift(..., lock_from_rois=True)`.
- **`tests/test_bounded_composition_drift.py`**:
  - Kept `#163` parity coverage and added `test_bounded_sobel_percentile_and_plateau_stay_within_sample_budget` (textured, uniform, mostly-flat, and 95th-percentile plateau scenes), `test_streaming_runner_guard_and_drift_match_full_frame_reference_bit_for_bit`, and `test_absent_optional_masks_avoid_full_frame_allocations`.

## 2. Verification & measured 23.04 MP memory impact

- `/usr/bin/time -l` `23.04 MP` (`1200×1200 → 4800×4800`, Apple M1 `8 GB` RAM) directly comparing `origin/main` (`fc0009e`) vs `work/f13-bounded-runner-roi-20261201`:
  - **`RestorationRunner.run()` (`texture_allowed` + `preserve` ROIs, `use_sobel_heuristic=True`, `include_drift_guard_mask=False`)**:
    - Baseline `origin/main` (`fc0009e`): `22.88 s` real, `1,076,987,440` B (`1027.1 MiB` / `1.00 GiB`) peak memory footprint, `1,011,204,096` B max RSS, `0` swaps.
    - Strip-streaming branch: `23.45 s` real, **`526,238,968` B (`501.9 MiB`)** peak memory footprint (**`-51.1%`** / `-525.2 MiB`), `583,319,552` B (`556.3 MiB`) max RSS, `0` swaps.
  - **Single-case `run_model_vs_bicubic_audition(..., generate_html=True)` (`23.04 MP`)**:
    - Baseline `origin/main` (`fc0009e`): `52.66 s` real, `1,162,086,032` B (`1.08 GiB`) peak memory footprint, `1,027,538,944` B (`979.9 MiB`) max RSS, `0` swaps.
    - Strip-streaming branch: `69.62 s` real, **`814,105,968` B (`776.4 MiB`)** peak memory footprint (**`-29.9%`** / `-331.9 MiB`), `767,328,256` B (`731.8 MiB`) max RSS, `0` swaps.
- Full verification suite (`NO_PROXY=127.0.0.1,localhost`):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`705/705` passed** (`124.709 s`).
  - `.venv/bin/python -m pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149/149` passed** (`78.42 s`).
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`, `tests/test-vosr-sweep.sh`: **all passed**.
  - Node syntax & DOM/contract checks (`editor.js`, `inspection.js`, `review-ui.js`, `test-studio-interactions.cjs` `8/8`, `review-ui.cjs` `1/1`, `test_browser_acceptance_report.mjs` `13/13`, `native-inspection-ui.cjs studio.html`) and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `~3.8 GiB` free on `/`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent). `tex_charmeuse_satin` (`646.5 MP`, `~1.94 GB` per uint8 array) remains gated on host disk/RAM headroom for `MultiDiffusionTiler` memmaps and GPU/disk capacity.
- External `E2..E4` gates remain open (`#134` / `MEL-88` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge PR `#164` once CI checks pass, then resolve external/owner `#134` (`MEL-88`) corpus split/slot + `mel_032` or provision live SDXL GPU worker (`F06`) / physical mobile hardware (`F08`).
