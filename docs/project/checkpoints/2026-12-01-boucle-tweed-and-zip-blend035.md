# Multi-case `RealeSR-general-v3` (`blend0.35`) calibration diagnostic · 2026-12-01

Parent task: `F13` / `MEL-66` (following `#155` cashmere `blend0.35` checkpoint replay).
Executed on clean `main` (`df681e114c458135f996246aa2416cbf9f6d27a3`, `working_tree_dirty: false`) on Apple M1 (`Darwin arm64`, `8 GB` unified RAM, `17 GiB` free on `/`) at `$0` API cost. This is an unfrozen two-case calibration diagnostic on non-conflicted CC0/PD calibration cases (`tex_boucle_tweed` and `mac_two_way_brass_zip`), not a frozen release candidate, held-out quality pass, or human review approval.

## 1. Execution command and resource measurement

Executed `scripts/audition-melato.py` under `.venv/bin/python` (`Python 3.11.17`) with:

- `--manifest experiments/corpus_manifest.json --master-root /Users/tyf12/melato-corpus/fidelis`
- `--split calibration --select-id tex_boucle_tweed --select-id mac_two_way_brass_zip`
- `--backend realesrgan_ncnn --model-id RealeSR-general-v3 --detail-blend-weight 0.35`
- `--blind-split calibration --evaluate-acceptance --split-preflight-manifest experiments/melato_corpus_manifest.json`
- `--raw-checkpoint-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/df681e1-calibration-blend035/raw-checkpoints`
- `--output-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/df681e1-calibration-blend035/audition`

Measured runtime (`/usr/bin/time -l`):

- Wall-clock runtime: **`135.60 s`** (`132.17 s` user, `14.92 s` sys)
- Peak RSS (`maximum resident set size`): **`1,469,677,568` bytes (~1,401.6 MiB)**, `0` swaps
- `RealeSR-general-v3` (`BSD-3-Clause`, `cleared_permissive`) `.bin` SHA-256: `01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`
- Source-split preflight confirmed neither selected case participates in the 12 manifest cross-split conflicts (`unique_source_hashes: 113`, `conflict_count: 12`, `unknown_hash_count: 14`, `error_count: 0`).

## 2. Case results and honest scope

### `tex_boucle_tweed` (`textiles`, `895×677 → 3580×2708`, `9.7 MP`)

- Source: `pd_wikimedia_boucle_fabric.jpg` (Public-Domain `PD-self`, SHA-256 `8f8cae1fb04202a28a9a92a616e70eeefc33ed1d288aa83fa2bb5bad0c1ab765`), previously un-auditioned with `RealeSR-general-v3`.
- Guarded composition: `tweed_dye` is an `interior_texture` / `texture_allowed` ROI (`63.9291%` of pixels, `3,408,733` interior pixels, `1,488,864` contour pixels), so `RealeSR-general-v3` (`detail_blend_weight: 0.35`) actively updated the textile interior (`candidate_4x.png` `327531c0...` vs `bicubic_4x.png` `bf2c48f9...`, `candidate_max_abs_diff: 43`, `candidate_mean_abs_diff: 1.519`).
- **Automated outcome**: **`PASS_MATERIAL_DETAIL`** (`failure_reasons: []`):
  - **Drift screening**: `PASS` (`9,520` blocks evaluated, `0` flagged, `max_block_shift_px: 0.0`, `min_block_coherence: 0.9327`, `locked_pixel_mismatches: 0`; `tweed_dye` ROI `candidate_edge_coherence: 0.9897`, `candidate_shift_px: 0.0`).
  - **F2 interior texture**: `interior_texture_variance_ratio: 1.130037`, `interior_midband_energy_ratio: 1.082876`, `passed: true`.
  - **F3 oversharpening restraint**: `contour_overshoot_mean: 0.157723`, `contour_overshoot_p95: 0.278399`, `contour_overshoot_frac: 0.022333`, `contour_nyquist_to_midband_ratio: 0.006946`, `contour_nyquist_gain_vs_bicubic: 1.081349`, `passed: true`.
  - **F4 fabric weave (`tweed_dye`)**: `weave_orientation_coherence: 0.988365`, `weave_fft_coherence: 0.998667`, `weave_energy_ratio: 1.000976`, `passed: true`.

### `mac_two_way_brass_zip` (`macros`, `1066×1600 → 4264×6400`, `27.3 MP`)

- Source: `cc0_wikimedia_zipper_2576.jpg` (`CC0-1.0`, SHA-256 `eeba1bc9b22e31368d2274bbe525633f52d9ac5cfd6cd63cc7ba4da03ae983ba`).
- **Guarded vs raw distinction (critical)**: The manifest declares only `zip_teeth` (`must_lock_base: true`, `policy: preserve`) and zero `texture_allowed` ROIs (`interior_texture_fraction: 0.0`, `hard_contour_fraction: 0.045`). Under the fail-closed unknown-region invariant (`AGENTS.md`), guarded `candidate_4x.png` equals `bicubic_4x.png` bit-for-bit (`sha256: 03b57251...`, `0` locked pixel mismatches, `26,800` blocks `0` flagged, `1.0×` interior variance, `0.0` overshoot). Thus `mac_two_way_brass_zip`'s guarded `PASS_MATERIAL_DETAIL` proves **fail-closed base and locked-ROI preservation**, not unguarded raw zipper-teeth quality. The raw unguarded `blend0.35` array (`raw_candidate.npy`, `pixel_sha256: 69b731d9...`) is preserved separately from `bicubic_base.npy` (`pixel_sha256: 8f6cb0cf...`).

### Acceptance & scope limits

- Both `candidate_4x.png` and `bicubic_4x.png` outputs passed `inspect_cached_generated_png(..., verify_crc=True)`.
- `audition_receipt.json` records `code_sha: "df681e114c458135f996246aa2416cbf9f6d27a3"`, `working_tree_dirty: false`, `evidence_scope: "unfrozen_diagnostic_no_human_review"`.
- `acceptance_summary.json` reports `overall_status: "failed"` (`incomplete_reproducibility_receipt`, `calibration_recipe_not_frozen`, `split_contamination_detected`, `incomplete_held_out_category_coverage`, `comparator_threshold_not_met`, `category_threshold_not_met`; `ballots: []`).

## 3. Private off-repo evidence index

Evidence root: `/Users/tyf12/melato-corpus/fidelis/release-evidence/df681e1-calibration-blend035/` (`artifact-index.json`):

| File relative to evidence root | Bytes | SHA-256 |
| --- | ---: | --- |
| `audition/audition_report.json` | 21688 | `1cc757e27244140d09f3465902337d3d4a1fd3d293e0c25016cb565465d91be5` |
| `audition/audition_receipt.json` | 1152 | `06fb760542c8369221d6b99210234824d3b8fd1265a3bf6bf1a26c8b2dfdb787` |
| `audition/acceptance_summary.json` | 59150 | `0bfef826cf9608f0c857d36e2c2670709e413b0a173d4c25e17b09d447fb53d6` |
| `audition/cases/tex_boucle_tweed/candidate_4x.png` | 10595719 | `327531c013c3391f927f10f46c0d5967be82dc221f5cfbd6c3cd9059879c692c` |
| `audition/cases/tex_boucle_tweed/bicubic_4x.png` | 10533019 | `bf2c48f948e35da0adb6553ce6fef38e026d5ec32493cf3aa22e142b68565537` |
| `audition/cases/mac_two_way_brass_zip/candidate_4x.png` | 41244855 | `03b572511defc245d591ff9baeec18336d646a7eaabffebdc3bc6101e2167a5f` |
| `audition/cases/mac_two_way_brass_zip/bicubic_4x.png` | 41244855 | `03b572511defc245d591ff9baeec18336d646a7eaabffebdc3bc6101e2167a5f` |
| `audition/blind/blind-ballot.json` | 1249 | `149982c01f0b17936fc96537806eb7eb970a1b241c3c2a6021e26b411184cf02` |
| `audition/blind/blind-answer-key.json` | 1152 | `06c9f62467c4b0e1aa049708be00611b1e7b8cf3c7d5187344f92014c0162b12` |
