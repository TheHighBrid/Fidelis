# Bounded strip and memmap evaluation for F2/F3 texture metrics · 2026-12-01

Parent task: `F13` / `MEL-66`.
Base commit: `23ca4e0` (`origin/main`). Branch: `work/f13-bounded-texture-metrics`.

## Summary

Bounded full-frame `float32` and `bool` allocations in `fidelis/eval/texture_metrics.py`, `fidelis/eval/detail_metrics.py`, and `fidelis/eval/material_metrics.py` without changing thresholds, kernels, border handling, frequency bands, or numerical results:

- Added `_all_finite` in `fidelis/eval/texture_metrics.py` (reused in `detail_metrics.py` and `material_metrics.py`) so `uint8`/`int` inputs return `True` without allocating full-frame boolean finiteness masks, and floating-point inputs check finiteness in 256-row strips.
- Replaced full-frame `cv2.Sobel`, `cv2.GaussianBlur(sigmaX=2.0)`, `cv2.dilate`, and `cv2.erode` calls with 256-row padded strips (`_STRIP_ROWS = 256`, `_SOBEL_MORPHO_PAD = 4`, `_GAUSSIAN_PAD = 16`).
- Added `_float32_plane` using disk-backed `tempfile` + `np.memmap` above `_MEMMAP_PIXEL_THRESHOLD = 16_000_000` (with explicit flush and `_mmap.close()` cleanup) and released `y_bic` before computing `y_cand` high-pass statistics so baseline and candidate frames do not accumulate simultaneously.

## Verification

- `tests/test_detail_metrics.py`: `8/8` tests pass, including bit-for-bit parity between default in-memory evaluation and forced strip/memmap evaluation (`_STRIP_ROWS=43`, `_MEMMAP_PIXEL_THRESHOLD=1024`) plus strip non-finite input fail-closed coverage.
- `git show origin/main:fidelis/eval/texture_metrics.py` parity check across `product_edges_real.png` and `fashion_fabric_real.png` (Lanczos & UnsharpMask, with and without ROIs): exact dictionary equality (`F2` and `F3`).
- Full suite on `work/f13-bounded-texture-metrics` code:
  - `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: `693/693` passed (`120.173s`).
  - `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: `149/149` passed (`69.58s`).
  - `tests/test-web-ui.sh` and `tests/smoke-test.sh`: passed; `git diff --check`: clean.
- `/usr/bin/time -l` `23.04 MP` (`4800×4800` synthetic `uint8`, `> _MEMMAP_PIXEL_THRESHOLD`) probe measuring `F2` + `F3` with identical outputs (`F2` `0.999389` / `0.996824`, `F3` `0.885655` / `5.4102`):
  - `origin/main` baseline: `7.00 s` real, `1,052,114,944` bytes max RSS, `1,026,164,176` bytes (~`978.6 MiB`) peak memory footprint, `0` swaps.
  - Bounded strip/memmap: `8.60 s` real, `862,748,672` bytes max RSS, `576,210,264` bytes (~`549.5 MiB`) peak memory footprint (~`44%` lower peak memory footprint), `0` swaps.

## Known limits and next concrete action

- This bounds `F2`/`F3` metric memory; caller `uint8` inputs, `pool_mask`/`contour_band` boolean arrays, and `spectral_memory.py` scratch requirements still apply on multi-hundred-megapixel canvases.
- Linear `MEL-66` (`F13`) was restored from `Done` (auto-closed by PR #157) back to `In Progress` because open `E2..E4` gates remain.
- Next concrete action: once PR #158 and PR #159 settle/merge, execute remaining non-conflicted `F13` calibration diagnostics (`tex_charmeuse_satin` / `macros`) and resolve open external `E2..E4` gates (`#134` split/slot reconciliation, missing `mel_032` + `14/60` corpus slots, live SDXL GPU worker, paid comparators, physical mobile QA, 30-case blind ballots, owner release signoff).
