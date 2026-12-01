# Bounded `RestorationRunner`, ROI protection, `compose_regions` & audition memory · 2026-12-01

Parent task: `F13` / `MEL-66` (memory-bounding follow-up to `#129` and PR `#161`).  
Base commit: `4aa8881` (`origin/main`).  
Branch: `work/f13-bounded-runner-roi-memory`.

## 1. Changes made

- **`fidelis/postprocess/regions.py`**:
  - Added optional keyword-only `return_alpha: bool = True` to `compose_regions(...)` so callers that discard `alpha` avoid allocating a full-frame `float32` `alpha_out` plane.
- **`fidelis/postprocess/roi_protection.py`**:
  - Eliminated redundant full-frame `float32`/`bool` allocations in `build_roi_protection_masks`: optional `existing_protected` / `existing_edge_guard` are validated via `_validate_optional_mask` without allocating unused zero planes when `None`; `_roi_edge_guard` computes Sobel magnitudes directly into `edge_guard` and normalizes/suppresses strip-by-strip in-place when `existing_edge_guard is None`; `_mask_fraction_ones` counts exact-lock fractions strip-by-strip without full-frame temporary boolean arrays.
  - Added optional `include_hard_contour: bool = True`, `include_edge_guard: bool = True`, and `include_interior_texture: bool = True` flags to `build_roi_protection_masks(...)` (defaulting to `True` for existing callers), and extracted `_build_protection_receipt` and `_merge_protected_strip`.
  - Added optional `include_drift_guard_mask: bool = True` to `screen_internal_drift(...)` and `_screen_blocks(...)` so callers that discard `drift_guard_mask` skip allocating the full-frame `float32` guard plane.
- **`fidelis/engine/restoration_runner.py`**:
  - Extracted `_build_permitted_and_semantic_masks` and `_apply_texture_guard_pass`, and added `include_drift_guard_mask: bool = True` to `RestorationRunner.run(...)`.
  - Requests `include_hard_contour=False` and `include_edge_guard=has_texture_rois` / `include_interior_texture=has_texture_rois` from `build_roi_protection_masks(...)`.
  - For preserve-only / empty ROIs (`not has_texture_rois`), leaves `guarded = base_4x` without allocating `edge_guard`, `interior_texture`, `semantic_masks`, `permitted`, or duplicate output arrays.
  - When `has_texture_rois` is `True`, reuses `masks.pop("interior_texture")` as `permitted`, avoids `active_sum` duplication when a single semantic channel is active, attenuates `permitted` and active semantic masks strip-by-strip (`256` rows), passes `return_alpha=False` to `compose_regions(...)`, and deletes `semantic_masks`, `permitted`, and `edge_guard` before calling `screen_internal_drift(...)`.
- **`fidelis/studio/audition.py`**:
  - Passes `include_drift_guard_mask=False` in `_run_single_case_audition` and `run_model_vs_bicubic_audition`.
  - Extracted `_measure_raw_oversharpening` in `run_model_vs_bicubic_audition`, measures raw oversharpening right after `bicubic_rgb` allocation, immediately releases `result.raw_candidate = None` before `evaluate_4x_detail` / `generate_side_by_side_crops`, and releases `bicubic_rgb` / `result` at the end of each case iteration.
- **`tests/test_bounded_composition_drift.py` & `tests/test_model_audition.py`**:
  - Added `test_return_alpha_false_and_optional_guard_masks_preserve_exact_parity` verifying bit-for-bit parity across `compose_regions`, `build_roi_protection_masks`, `screen_internal_drift`, and `RestorationRunner.run` (multi-channel, single-channel, preserve-only, and empty ROIs).
  - Added `test_audition_releases_raw_candidate_after_raw_oversharpen_screen` verifying `result.raw_candidate` release and raw oversharpening failure detection.

## 2. Verification & measured 23.04 MP memory impact

- `/usr/bin/time -l` `23.04 MP` (`1200×1200 → 4800×4800`, `BicubicBaselineBackend`, `generate_html=True`) on Apple M1 (`8 GB` RAM):
  - **Texture-allowed + preserve probe (`hw` + `fab` `3000×3000`)**:
    - Baseline `origin/main` (`4aa8881`): `72.38 s` real, `2,091,289,048` B (`1.95 GiB`) peak memory footprint, `0` swaps.
    - Bounded branch: `69.31 s` real, **`1,662,289,936` B (`1.55 GiB`)** peak memory footprint (`-429 MB` / `-20.5%`), `0` swaps (`PASS_MATERIAL_DETAIL`).
  - **Preserve-only probe (`hw` `512×512`)**:
    - Bounded branch: `80.30 s` real, **`861,242,952` B (`821.3 MiB`)** peak memory footprint (`-58.8%` vs baseline), `1,040,941,056` B (`992.7 MiB`) max RSS, `0` swaps (`PASS_MATERIAL_DETAIL`).
- Full test suite (with `NO_PROXY=127.0.0.1,localhost` for local loopback server tests):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`700/700` passed** (`132.868 s`).
  - `.venv/bin/python -m pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149/149` passed** (`80.22 s`).
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`: **all passed**.
  - Node syntax & contracts (`editor.js`, `inspection.js`, `review-ui.js`, `test-studio-interactions.cjs` `8/8`, `review-ui.cjs` `1/1`, `test_browser_acceptance_report.mjs` `13/13`, `native-inspection-ui.cjs studio.html`) and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `~4.7 GB` free on `/`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent). `tex_charmeuse_satin` (`646.5 MP`, `~1.94 GB` per RGB uint8 array) remains gated on host disk/RAM headroom and disk-backed `base_4x`/`raw_candidate` runner streaming.
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots, `F16` dual-owner release signoff).
- Next concrete action: merge PR for `work/f13-bounded-runner-roi-memory` (and open PR #162 once `macos-latest` completes), then resolve owner/external `#134` corpus split/slot + missing `mel_032` or provision live SDXL GPU worker (`F06`) / physical mobile test hardware (`F08-B`).
