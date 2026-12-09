# Memmap-backed `RestorationRunner`, `MultiDiffusionTiler`, `compose_regions` & `audition.py` · 2026-12-08

Parent task: `F13` / `MEL-66` (follow-up to PR `#164` and `#167`).  
Base commit: `7aa8d0c` (`origin/main`, PR `#167`).  
Branch: `work/f13-memmap-runner-audition`.

## 1. Changes made

- **`fidelis/postprocess/regions.py`**:
  - Added `alloc_array_buffer(shape, dtype, *, memmap_threshold=None)` backed by an unlinked `tempfile.TemporaryFile` `np.memmap(..., mode="r+")` above `_MEMMAP_PIXEL_THRESHOLD` (`16_000_000` px) so multi-hundred-megapixel RGB/alpha buffers are disk-backed and automatically reclaimed when dereferenced without full-frame RAM allocations.
  - Added `copy_array_strips(src, *, memmap_threshold=None, strip_rows=_COMPOSE_STRIP_ROWS)` for strip-wise copying into a bounded buffer.
  - Added optional `out=` target support on `compose_regions(...)` and `compose_regions_streaming(...)`, and allocated `result` / `alpha_out` via `alloc_array_buffer(...)`.
- **`fidelis/engine/tiler.py`**:
  - Added optional `out=` target support on `MultiDiffusionTiler.process(...)` and `_normalize_output(...)`, and allocated normalized outputs above `_MEMMAP_PIXEL_THRESHOLD` via `alloc_array_buffer(...)` so `RealESRGANNCNNBackend.restore(...)` blends `detail_blend_weight` in-place in 256-row strips without a second full-frame array.
- **`fidelis/engine/restoration_runner.py`**:
  - Updated `_bicubic_upscale(...)` above `_MEMMAP_PIXEL_THRESHOLD` to write into a memmap-backed buffer: exact integer scale factors resize 256-row-aligned padded source strips (`_bicubic_upscale_integer_strips`, 4-row context padding) with bit-for-bit PIL `BICUBIC` parity, and non-integer target sizes copy 256-row crops (`_bicubic_upscale_crop_strips`) and immediately close the temporary `PIL.Image`.
  - Replaced `base_4x.copy()` (`BicubicBaselineBackend.restore`) and `raw_candidate.copy()` (`apply_texture_guard=False`) with `copy_array_strips(...)`.
  - Added optional `keep_base_4x: bool = False` on `RestorationRunner.run(...)` and `base_4x: np.ndarray | None = None` on `RestorationResult`.
- **`fidelis/engine/checkpoints.py`**:
  - Updated `_write_npy_atomic(...)` to write the `.npy` v1.0 header and stream 256-row strips instead of calling full-frame `np.ascontiguousarray(array, dtype=np.uint8)` (which previously materialized memmaps back into RAM).
- **`fidelis/studio/audition.py`**:
  - Updated `_run_single_case_audition(...)` and `run_model_vs_bicubic_audition(...)` to pass `keep_base_4x=True`, reuse `result.base_4x` instead of running a duplicate `_bicubic_upscale(...)`, and clear `result.base_4x = None` after crop generation.
- **`tests/test_memmap_runner_audition.py`**, **`tests/test_model_audition.py`**, and **`.github/workflows/ci.yml`**:
  - Added bit-for-bit parity and memmap lifecycle coverage across `alloc_array_buffer`, `copy_array_strips`, `_bicubic_upscale` (integer and non-integer scales), `MultiDiffusionTiler.process(..., out=...)`, `compose_regions`, `_write_npy_atomic`, and end-to-end `RestorationRunner` + `run_model_vs_bicubic_audition`, updated `test_audition_streams_full_frame_pngs_and_reuses_runner_bicubic_reference`, and wired `tests/test_memmap_runner_audition.py` into CI.

## 2. Verification & measured 23.04 MP memory impact

- `/usr/bin/time -l` `23.04 MP` (`1200×1200 → 4800×4800`, `fabric` `[400, 400, 2000, 2000]` + `seam` `[100, 100, 250, 250]`, Apple M1 `8 GB` RAM):
  - **`RestorationRunner.run()`**: `21.95 s` real, **`395,019,416` B (`376.7 MiB`)** peak memory footprint (`612,106,240` B max RSS, `0` swaps), vs `526,238,968` B (`501.9 MiB`) recorded on `fc0009e`/`PR #164` (`-24.9%`).
  - **Single-case `run_model_vs_bicubic_audition(..., generate_html=True)`**:
    - Baseline `origin/main` (`085e2b5`): `95.05 s` real, `1,376,929,712` B (`1,313.1 MiB` / `1.28 GiB`) peak memory footprint, `1,105,313,792` B max RSS, `0` swaps.
    - Branch `work/f13-memmap-runner-audition`: `85.66 s` real, **`1,003,833,144` B (`957.3 MiB`)** peak memory footprint (**`-27.1%`** / `-355.8 MiB`), `1,453,260,800` B max RSS, `0` swaps.
- Full verification (`NO_PROXY=127.0.0.1,localhost`):
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`710/710` passed** (`148.729 s`).
  - `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149/149` passed** (`79.17 s`).
  - `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`, `tests/test-pipeline-instrumentation.sh`, `tests/test-vosr-sweep.sh`: **all passed**.
  - Node syntax & DOM/contract checks (`editor.js`, `test-studio-interactions.cjs` `8/8`, `review-ui.cjs` `1/1`, `test_browser_acceptance_report.mjs` `13/13`, `native-inspection-ui.cjs studio.html`) and `git diff --check`: **all passed**.

## 3. Known limits and next concrete action

- Host capability boundaries remain unchanged (`8 GB` unified RAM, `~21–22 GiB` free on `/System/Volumes/Data`, `nvidia_smi` absent, `127.0.0.1:8188` ComfyUI/SDXL weights absent, `adb`/`idevice_id` absent). `tex_charmeuse_satin` (`646.5 MP`, `~11.45 GiB` tiler peak disk + `~3.62 GiB` raw checkpoints + PNGs) remains gated on disk headroom and non-RGB bool/percentile allocations in `texture_metrics.py`.
- External `E2..E4` gates remain open (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators under `$0` policy, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots & owner creative signoff, `F16` dual-owner release signoff).
- Next concrete action: merge this PR once CI passes, then resolve external/owner `#134` corpus split/slot reconciliation (`mel_032` + 14 missing slots) or provision external SDXL GPU worker (`F06`) / physical mobile touch hardware (`F08`).
