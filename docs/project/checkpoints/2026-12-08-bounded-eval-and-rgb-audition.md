# Bounded F2/F3 bool masks, streaming percentiles, F4 fabric memmaps & zero-copy RGB audition · 2026-12-08

Parent task: `F13` / `MEL-66` (follow-up to PR `#168` `1eb2e23`).  
Base commit: `1eb2e23` (`origin/main`, PR `#168`).  
Branch: `work/f13-bounded-texture-material-metrics`.

## 1. Changes made

- **`fidelis/eval/texture_metrics.py`**:
  - Generalized `_float32_plane` via `_memmap_plane(shape, dtype)` backed by `tempfile.TemporaryDirectory` + `np.memmap` above `_MEMMAP_PIXEL_THRESHOLD` (`16_000_000` px) and added `_bool_plane(shape)` for `bool` mask planes (`pool_mask`, `interior_mask`, `roi_mask`, `contour_core`, `contour_band`), avoiding multi-hundred-megapixel RAM mask allocations.
  - Added bounded streaming percentile helpers (`_bounded_stream_percentile`, `_stream_min_max_count`, `_stream_window_hist`, `_stream_pivot_stats`, `_resolve_stream_plateau`, `_collect_window_percentile`, `_percentile_lerp_f32`) with `_MAX_PERCENTILE_SAMPLES = 1_000_000` and `_PERCENTILE_HIST_BINS = 65536`. For `<= 1_000_000` samples, behavior stays bit-for-bit identical to `np.percentile`; above `1_000_000` samples, `_texture_interior_mask`, `_contour_band`, and `_contour_excursion` stream 256-row strips with O(1) RAM instead of concatenating full-ROI float32 vectors in RAM.
- **`fidelis/eval/material_metrics.py`**:
  - Updated `_measure_fabric` to allocate `yr` / `yc` via `_float32_plane` + `_fill_bt709_luminance` when a fabric ROI exceeds `_MEMMAP_PIXEL_THRESHOLD`.
  - Updated `_weave_spectrum` above `_MEMMAP_PIXEL_THRESHOLD` to compute strip-wise means (`_strip_mean_f32`) and zero-mean `_float32_plane` buffers (`_fill_zero_mean`) before calling `spectral_weave_coherence`.
- **`fidelis/studio/audition.py`**:
  - Updated `_run_single_case_audition` to pass `src`, `result.image`, and `bicubic_bgr=bicubic_rgb` with `input_color_order="rgb"` to `measure_pipeline_metrics`, eliminating two redundant full-frame `[:, :, ::-1]` BGR/RGB RAM copies.
- **`tests/test_detail_metrics.py`**:
  - Added coverage for bounded streaming percentiles under `_MAX_PERCENTILE_SAMPLES = 512`, plateau percentile resolution, flat-image `any_core == False` handling, `_bool_plane` memmap backing, and `_measure_fabric` / `_weave_spectrum` memmap luminance/zero-mean parity.

## 2. Verification & measured 100 MP memory impact

- `/usr/bin/time -l` `100 MP` (`10000×10000` full-frame `measure_interior_texture_retention` + `measure_oversharpening_restraint` on memmap-backed `uint8` inputs, Apple M1 `8 GB` RAM):
  - Baseline `origin/main` (`7aa8d0c`): `30.73 s` real, **`1,580,862,440` B (`1,507.6 MiB`)** peak memory footprint (`1,946,058,752` B max RSS, `0` swaps).
  - Branch `work/f13-bounded-texture-material-metrics`: `28.44 s` real, **`243,042,392` B (`231.8 MiB`)** peak memory footprint (**`-84.6%`** / `-1,275.8 MiB`, `2,034,876,416` B max RSS, `0` swaps).
- `/usr/bin/time -l` `23.04 MP` (`1200×1200 → 4800×4800`, `fabric` `[400, 400, 2000, 2000]` + `seam` `[100, 100, 250, 250]`) `run_model_vs_bicubic_audition(..., generate_html=True)`:
  - `69.62 s` real, **`1,052,673,944` B (`1,003.9 MiB`)** peak memory footprint (`1,525,121,024` B max RSS, `0` swaps).

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `~21 GiB` free on `/System/Volumes/Data`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent).
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge this PR once CI passes, optionally run `tex_charmeuse_satin` (`646.5 MP`) diagnostic if disk headroom suffices, and resolve external/owner gates (`#134` corpus slots/`mel_032`, live SDXL GPU worker, physical touch hardware).
