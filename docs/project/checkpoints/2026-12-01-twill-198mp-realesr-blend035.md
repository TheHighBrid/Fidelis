# 198.7 MP `tex_cotton_twill_chino` `RealeSR-general-v3` (`blend0.35`) calibration diagnostic · 2026-12-01

Parent task: `F13` / `MEL-66` (following `#157` two-case `blend0.35` diagnostic and `#155` cashmere `blend0.35` replay).
Executed on clean branch `work/resume-20261201` (`ce11c96a965924fcdc86216a19fc5fa13c7dde3e`, based on `origin/main` `23ca4e0`, `working_tree_dirty: false`) on Apple M1 (`Darwin arm64`, `8 GB` unified RAM, `10 GiB` free on `/` after artifact write) at `$0` API cost. This is an unfrozen single-case calibration diagnostic on non-conflicted CC0 calibration case `tex_cotton_twill_chino`, not a frozen release candidate, held-out quality pass, or human review approval.

## 1. Memory-bounding changes on `ce11c96`

Prior to `ce11c96`, `RealESRGANNCNNBackend.restore` (`fidelis/studio/hybrid_texture.py`) invoked `MultiDiffusionTiler.process` (`fidelis/engine/tiler.py`) with full-frame in-memory `float32` accumulators (`2.38 GB` canvas + `0.79 GB` weights + `2.38 GB` normalization on `198.7 MP`) and then allocated additional full-frame `float32` buffers for `detail_blend_weight < 1.0`. Commit `ce11c96` adds:

- Disk-backed row-mapped `np.memmap` accumulation in `MultiDiffusionTiler.process` above `_MEMMAP_PIXEL_THRESHOLD = 16_000_000` with strip-wise normalization (`_NORMALIZE_STRIP_ROWS = 256`) directly into the target array.
- Strip-wise `detail_blend_weight` blending (`_DETAIL_BLEND_STRIP_ROWS = 256`) in `RealESRGANNCNNBackend.restore`, eliminating full-frame `float32` blend allocations.
- Bitwise-parity unit tests in `tests/test_tiler.py` (`test_memmap_tiler_matches_in_memory_bit_for_bit`) and `tests/test_hybrid_texture.py` (`test_detail_blend_weight_strip_blend_matches_full_array_across_strip_boundaries`).

## 2. Execution command and resource measurement

Executed `scripts/audition-melato.py` under `.venv/bin/python` (`Python 3.11.17`) with:

- `--manifest experiments/corpus_manifest.json --master-root /Users/tyf12/melato-corpus/fidelis`
- `--split calibration --select-id tex_cotton_twill_chino`
- `--backend realesrgan_ncnn --model-id RealeSR-general-v3 --detail-blend-weight 0.35`
- `--blind-split calibration --evaluate-acceptance --split-preflight-manifest experiments/melato_corpus_manifest.json`
- `--raw-checkpoint-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/ce11c96-twill-blend035/raw-checkpoints`
- `--output-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/ce11c96-twill-blend035/audition`

Measured runtime (`/usr/bin/time -l`):

- Wall-clock runtime: **`1833.92 s`** (`773.83 s` user, `244.56 s` sys)
- Peak RSS (`maximum resident set size`): **`2,321,268,736` bytes (~2.16 GiB)**, **`0` swaps**
- `RealeSR-general-v3` (`BSD-3-Clause`, `cleared_permissive`) `.bin` SHA-256: `01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`
- Source-split preflight confirmed `tex_cotton_twill_chino` does not participate in the 12 manifest cross-split conflicts (`unique_source_hashes: 113`, `conflict_count: 12`, `unknown_hash_count: 14`, `error_count: 0`).

## 3. Case results and honest scope

### `tex_cotton_twill_chino` (`textiles`, `4351×2854 → 17404×11416`, `198.7 MP`)

- Source: `cc0_wikimedia_chino_twill_dsc02850.jpg` (`CC0-1.0`, file SHA-256 `eca7ad1ab4f540d9efbcd2b37eeb86a705ad8b96be63ba7ed63ce3c6541cc55f`, pixel SHA-256 `4240df676be49506b9f61f9b7e18c0f1b029679a5a5ea2cc04e956f48c583f98`).
- Guarded composition: `diagonal_wale` (`rect: [2612, 1712, 12180, 7992]`) is an `interior_texture` / `texture_allowed` ROI (`48.9936%` of pixels, `53,538,427` interior pixels, `21,412,645` contour pixels), so `RealeSR-general-v3` (`detail_blend_weight: 0.35`) actively updated the textile interior (`candidate_max_abs_diff: 29`, `candidate_mean_abs_diff: 0.71`).
- **Automated outcome**: **`PASS_MATERIAL_DETAIL`** (`failure_reasons: []`):
  - **Drift screening**: `PASS` (`194,208` blocks evaluated, `0` flagged, `max_block_shift_px: 0.0`, `min_block_coherence: 0.9447`, `locked_pixel_mismatches: 0`; `diagonal_wale` ROI `candidate_edge_coherence: 0.9945`, `candidate_shift_px: 0.0`).
  - **F2 interior texture**: `interior_texture_variance_ratio: 1.022967`, `interior_midband_energy_ratio: 1.021798`, `passed: true`.
  - **F3 oversharpening restraint**: `contour_overshoot_mean: 0.06624`, `contour_overshoot_p95: 0.0`, `contour_overshoot_frac: 0.012022`, `contour_nyquist_to_midband_ratio: 0.010915`, `contour_nyquist_gain_vs_bicubic: 0.852485`, `passed: true`.
  - **F4 fabric weave (`diagonal_wale`)**: `weave_orientation_coherence: 0.992923`, `weave_fft_coherence: 1.0`, `weave_energy_ratio: 1.005467`, `passed: true`.

### Acceptance & scope limits

- Both `candidate_4x.png` (`131,589,307` bytes) and `bicubic_4x.png` (`118,901,757` bytes) passed `inspect_cached_generated_png(..., expected_size=(17404, 11416), verify_crc=True)`.
- `audition_receipt.json` records `code_sha: "ce11c96a965924fcdc86216a19fc5fa13c7dde3e"`, `working_tree_dirty: false`, `evidence_scope: "unfrozen_diagnostic_no_human_review"`.
- `acceptance_summary.json` reports `overall_status: "failed"` (`incomplete_reproducibility_receipt`, `calibration_recipe_not_frozen`, `split_contamination_detected`, `incomplete_held_out_category_coverage`, `comparator_threshold_not_met`, `category_threshold_not_met`; `ballots: []`).

## 4. Private off-repo evidence index

Evidence root: `/Users/tyf12/melato-corpus/fidelis/release-evidence/ce11c96-twill-blend035/` (`artifact-index.json`):

| File relative to evidence root | Bytes | SHA-256 |
| --- | ---: | --- |
| `audition/audition_report.json` | 12573 | `6f967f1e50cfc9bba43c2f9c496dc08f37c6fd0f7c3e99a38dff6c14dcfa52eb` |
| `audition/audition_receipt.json` | 1055 | `25aa59e0fb6024c7d714a00ca07d3b247b49177ee987255d7d5139d535aba6f0` |
| `audition/acceptance_summary.json` | 57924 | `5ddb59055d9fd103e1a31916e9ef13862da6c6ff2de4cbb495366686225806a7` |
| `audition/cases/tex_cotton_twill_chino/candidate_4x.png` | 131589307 | `6fa0e05aa428728fad3c0313339a02528804c17da3ffacf1d3a4539ea6e454d9` |
| `audition/cases/tex_cotton_twill_chino/bicubic_4x.png` | 118901757 | `48145cbf49a2d0d07e3cb41ae61975d179c6ced4cca2f0e3b2842b650435b884` |
| `audition/blind/blind-ballot.json` | 756 | `984665219ce6801d1f3e4678913dffa1c62e9017e0a735cb02e1cc543375382e` |
| `audition/blind/blind-answer-key.json` | 707 | `640ac3cba4116081e5ebb6ff6c703a486a5c02a0721644630f8c529f90bc6d46` |
| `raw-checkpoints/tex_cotton_twill_chino/checkpoint_receipt.json` | 3657 | `10b761f77cfdfbb5d11c064da4dced90aedfaded05c34975aac2f42e2a70c305` |
