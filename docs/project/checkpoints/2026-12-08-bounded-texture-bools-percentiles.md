# Bounded `texture_metrics` bool planes, streaming percentiles & large-ROI `material_metrics` · 2026-12-08

Parent task: `F13` / `MEL-66` (follow-up to PR `#168`).  
Base commit: `1eb2e23` (`origin/main`, PR `#168`).  
Branch: `work/f13-bounded-texture-bools-20261208`.

## 1. Changes made

- **`fidelis/eval/texture_metrics.py`**:
  - Generalized `_float32_plane` into `_temp_plane(shape, dtype)` with `_bool_plane(shape)` (`np.memmap` backed above `_MEMMAP_PIXEL_THRESHOLD = 16_000_000` px) so `interior_mask` and `contour_band` are disk-backed on multi-hundred-megapixel grids instead of allocating full-frame RAM bool planes.
  - Eliminated full-frame `pool_mask`, `roi_mask`, and `contour_core` allocations by computing texture pool and ROI scope masks per `_STRIP_ROWS` (`256`-row) strip directly from normalized ROI rectangles (`_partition_texture_rects`, `_texture_pool_strip`, `_roi_scope_strip`) and dilating padded Sobel core strips directly into `contour_band` (`_populate_contour_band`).
  - Replaced unbounded full-frame `np.concatenate` value vectors (`_masked_values_strips`, `_contour_excursion`) and full-frame `np.percentile` calls with `_bounded_strip_percentiles` / `_solve_single_percentile` (`_MAX_PERCENTILE_SAMPLES = 1_000_000`, 65536-bin histogram narrowing + mode-pivot plateau resolution `_resolve_strip_plateau`), using a single-pass `np.percentile` fast path only when total active samples fit within `_MAX_PERCENTILE_SAMPLES`.
- **`fidelis/eval/material_metrics.py`**:
  - Updated `_measure_fabric` to allocate per-ROI `yr` / `yc` via `_float32_plane` + `_fill_bt709_luminance` instead of full-ROI in-memory `_bt709_luminance`.
  - Updated `_weave_spectrum` above `_MEMMAP_PIXEL_THRESHOLD` to compute strip-wise mean and zero-centered `yr_zm` / `yc_zm` into `_float32_plane` buffers (`_strip_mean`, `_fill_zero_mean`) before calling `spectral_weave_coherence`.
- **`tests/test_detail_metrics.py`**:
  - Added `test_bounded_bool_plane_and_plateau_percentile_parity` covering `_bool_plane` memmap lifecycle, bounded streaming percentiles + plateau fallback (`max_samples=32`/`64`), and `material_metrics` memmap zero-mean parity alongside `test_f2_f3_strip_and_memmap_match_in_memory_bit_for_bit`.

## 2. Verification & measured 23.04 MP memory impact

- `/usr/bin/time -l` `23.04 MP` (`4800×4800`, `fabric` `[300, 300, 4100, 4100]` (`16.81 MP`) + `seam` `[50, 50, 200, 200]`, Apple M1 `8 GB` RAM) `measure_scale_matched_metrics(...)`:
  - Baseline (`7aa8d0c`, identical `fidelis/eval/` to `origin/main` `1eb2e23`): `38.45 s` real, `944,832,512` B (`901.1 MiB`) max RSS, `767,608,296` B (`732.0 MiB`) peak memory footprint, `0` swaps.
  - Branch `work/f13-bounded-texture-bools-20261208`: `33.85 s` real, `769,802,240` B (`734.1 MiB`, `-18.5%`) max RSS, **`574,752,160` B (`548.1 MiB`)** peak memory footprint (**`-25.1%`** / `-183.9 MiB`), **`0` swaps**.
- Full verification (`NO_PROXY=127.0.0.1,localhost`):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`711/711` passed** (`125.974 s`).
  - `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149/149` passed** (`68.64 s`).
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`, `tests/test-vosr-sweep.sh`: **all passed**.
  - Node syntax & DOM/contract checks (`editor.js`, `test-studio-interactions.cjs` `8/8`, `review-ui.cjs` `1/1`, `test_browser_acceptance_report.mjs` `13/13`, `native-inspection-ui.cjs studio.html`) and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `~21 GiB` free on `/`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent). `tex_charmeuse_satin` (`646.5 MP`, `~11.45 GiB` tiler peak disk + `~3.62 GiB` raw checkpoints + PNGs + `~5.17 GiB` `spectral_memory` FFT scratch) remains gated on disk headroom rather than `texture_metrics.py` RAM bool/percentile allocations.
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge this PR once CI passes, then resolve external/owner `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) or provision external SDXL GPU worker (`F06`) / physical mobile touch hardware (`F08`).
