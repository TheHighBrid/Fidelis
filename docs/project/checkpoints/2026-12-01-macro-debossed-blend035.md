# `163.8 MP` `mac_debossed_leather_stamp` `RealeSR-general-v3` (`blend0.35`) calibration diagnostic · 2026-12-01

Parent task: `F13` / `MEL-66` (following PR `#164` `47c81fb` strip-streaming `RestorationRunner` / ROI protection and `#165` macro batch1).  
Executed on clean `origin/main` (`47c81fb266354f38e614e3d141f6d978c7ecfe02`, `working_tree_dirty: false`) in dedicated worktree `work/f13-macro-debossed-20261201` on Apple M1 (`Darwin arm64`, `8 GB` unified RAM, `1.6 GiB` free on `/` after artifact write) at `$0` API cost. This is an unfrozen single-case calibration diagnostic on non-conflicted Public-Domain macro case `mac_debossed_leather_stamp`, not a frozen release candidate, held-out quality pass, or human review approval.

## 1. Execution command and resource measurement

Executed `scripts/audition-melato.py` under `.venv/bin/python` (`Python 3.11.17`) with:

- `--manifest experiments/corpus_manifest.json --master-root /Users/tyf12/melato-corpus/fidelis`
- `--split calibration --select-id mac_debossed_leather_stamp`
- `--backend realesrgan_ncnn --model-id RealeSR-general-v3 --detail-blend-weight 0.35`
- `--blind-split calibration --evaluate-acceptance --split-preflight-manifest experiments/melato_corpus_manifest.json`
- `--raw-checkpoint-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/47c81fb-macro-debossed-blend035/raw-checkpoints`
- `--output-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/47c81fb-macro-debossed-blend035/audition`

Measured runtime (`/usr/bin/time -l`):

- Wall-clock runtime: **`474.60 s`** (`408.39 s` user, `74.62 s` sys)
- Max RSS (`maximum resident set size`): **`2,454,831,104` bytes (`2.29 GiB`)**
- Peak memory footprint: **`4,346,811,240` bytes (`4.05 GiB`)**, **`0` swaps**
- `RealeSR-general-v3` (`BSD-3-Clause`, `cleared_permissive`) `.bin` SHA-256: `01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`
- Source-split preflight recorded in `audition_receipt.json` confirmed `unique_source_hashes: 113`, `conflict_count: 12`, `unknown_hash_count: 14`, `error_count: 0`, and `mac_debossed_leather_stamp` does not participate in the 12 manifest cross-split conflicts.

## 2. Case results and guarded-vs-raw distinction

### `mac_debossed_leather_stamp` (`macros`, `3917×2614 → 15668×10456`, `163.8 MP`)

- Source: `pd_wikimedia_cigarette_case_dp275566.jpg` (`PUBLIC-DOMAIN`, file SHA-256 `08b54d06602c730c8b6840b83a22bf78debca061e5239b9644d344d5724f9371`).
- Guarded composition: declares `foil_stamp` (`kind: logo`, `role: hard_contour`, `policy: preserve`, `rect: [5640, 4496, 4232, 732]`, `locked_fraction: 0.018909`) and zero `texture_allowed` ROIs. Under the fail-closed unknown-region and explicit-lock invariant (`AGENTS.md`), guarded `candidate_4x.png` remained bitwise equal to `bicubic_4x.png` (`sha256: 23966bfe5cbf19d72e311609d3f0a03d80d75e67449fe4cdb59aa9bb7879f596`, `234,208,219` bytes), proving exact base/ROI preservation rather than unguarded raw stamp texture quality.
- **Automated outcome**: **`PASS_MATERIAL_DETAIL`** (`failure_reasons: []`):
  - **Drift screening**: `PASS` (`160,230` blocks evaluated, `0` flagged, `max_block_shift_px: 0.0`, `min_block_coherence: 1.0`, `locked_pixel_mismatches: 0`; `foil_stamp` `candidate_edge_coherence: 1.0`, `candidate_max_abs_diff: 0`, `candidate_mean_abs_diff: 0.0`).
  - **F2 interior texture**: `interior_texture_variance_ratio: 1.0`, `interior_midband_energy_ratio: 1.0`, `interior_pixel_count: 76,655,939`, `passed: true`.
  - **F3 oversharpening restraint**: `contour_overshoot_mean: 0.0`, `contour_overshoot_p95: 0.0`, `contour_overshoot_frac: 0.0`, `contour_nyquist_to_midband_ratio: 0.005862`, `contour_nyquist_gain_vs_bicubic: 1.0`, `contour_pixel_count: 747,215`, `passed: true`.
  - **F4 fabric/hardware**: `fabric_rois_evaluated: 0`, `hardware_seam_rois_evaluated: 0`, `locked_pixel_mismatches: 0`, `passed: true`.
- Raw unguarded pass (`raw_candidate.npy`, `491,473,952` bytes, `pixel_sha256: 777d505577f7349917077040ee2da4dbb2da5af379585b6b0fe8fe2f1fe94b59`) is preserved separately from `bicubic_base.npy` (`491,473,952` bytes, `pixel_sha256: e296909d373ba855af70a49c5e731756e0d4794888c0e21088766482cc841a0d`).

### Acceptance & PNG integrity verification

- Both full-frame PNGs (`15668×10456`) and all 8 `100%` / `200%` crop PNGs passed `fidelis.studio.png.inspect_cached_generated_png(..., verify_crc=True)` with `iend_complete: True`.
- `audition_receipt.json` records `code_sha: "47c81fb266354f38e614e3d141f6d978c7ecfe02"`, `working_tree_dirty: false`, `evidence_scope: "unfrozen_diagnostic_no_human_review"`.
- `acceptance_summary.json` reports `overall_status: "failed"` (`blocking_reasons`: `incomplete_reproducibility_receipt`, `calibration_recipe_not_frozen`, `split_contamination_detected`, `incomplete_held_out_category_coverage`, `comparator_threshold_not_met`, `category_threshold_not_met`; `ballots: []`).

## 3. Private off-repo evidence index

Evidence root: `/Users/tyf12/melato-corpus/fidelis/release-evidence/47c81fb-macro-debossed-blend035/`:

| File relative to evidence root | Bytes | SHA-256 |
| --- | ---: | --- |
| `audition/audition_report.json` | 12492 | `448d6cd397eceec8a0ae8c26b9b3379170eab0eecd598a3fc31cb773f128c079` |
| `audition/audition_receipt.json` | 1059 | `3e0be1e8136c2a9dd570ba0756923c189348345bfc723bfbdd1f6b8cbb474ff0` |
| `audition/acceptance_summary.json` | 59124 | `e16bf116f250834f94552144441a4258cf261a6423ac8dc297dcd5809f8ac0ca` |
| `audition/audition_report.html` | 8726 | `a17bc9d9ae8fda9bfe38c0eff7ea5ceea415d126fa2a13f6291bb35d56024904` |
| `audition/blind/blind-ballot.json` | 774 | `4536f14c73e67eba5cd727b13eeeeb327f03addcf2c11512fa213bb9a98e5d2a` |
| `audition/blind/blind-answer-key.json` | 735 | `b63fd6d0b38142409dc9c09bfcebf6652a86136e940caec9e662553232d4bf01` |
| `audition/cases/mac_debossed_leather_stamp/candidate_4x.png` | 234208219 | `23966bfe5cbf19d72e311609d3f0a03d80d75e67449fe4cdb59aa9bb7879f596` |
| `audition/cases/mac_debossed_leather_stamp/bicubic_4x.png` | 234208219 | `23966bfe5cbf19d72e311609d3f0a03d80d75e67449fe4cdb59aa9bb7879f596` |
| `raw-checkpoints/mac_debossed_leather_stamp/checkpoint_receipt.json` | 3646 | `cfab00e27e4325de7c69728698939eb662abeaa33db35ae14391198ef6ebf597` |
| `raw-checkpoints/mac_debossed_leather_stamp/raw_candidate.npy` | 491473952 | `7b05062294db246b473ffdbf03d45b98319ad0c88bc0fc18537801936a20c28f` |
| `raw-checkpoints/mac_debossed_leather_stamp/bicubic_base.npy` | 491473952 | `1d2d208bebd64f9d6590a18f3e2df8875febb6764f68fbc288fd09e00977a026` |
