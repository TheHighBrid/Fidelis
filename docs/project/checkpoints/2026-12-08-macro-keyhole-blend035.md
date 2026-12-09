# `195.1 MP` `mac_keyhole_buttonhole` `RealeSR-general-v3` (`blend0.35`) calibration diagnostic · 2026-12-08

Parent task: `F13` / `MEL-66` (following PR `#166` `085e2b5` `mac_debossed_leather_stamp` diagnostic).  
Executed on clean `origin/main` (`085e2b5bbdae3a7da99071ae75a88b6fb4d774c6`, `working_tree_dirty: false`) in dedicated worktree `work/f13-macro-keyhole-20261208` on Apple M1 (`Darwin arm64`, `8 GB` unified RAM, `21 GiB` free on `/System/Volumes/Data` after artifact write) at `$0` API cost. This is an unfrozen single-case calibration diagnostic on non-conflicted `CC0-1.0` macro case `mac_keyhole_buttonhole`, not a frozen release candidate, held-out quality pass, or human review approval.

## 1. Execution command and resource measurement

Executed `scripts/audition-melato.py` under `../../.venv/bin/python` (`Python 3.11.17`) with:

- `--manifest experiments/corpus_manifest.json --master-root /Users/tyf12/melato-corpus/fidelis`
- `--split calibration --select-id mac_keyhole_buttonhole`
- `--backend realesrgan_ncnn --model-id RealeSR-general-v3 --detail-blend-weight 0.35`
- `--blind-split calibration --evaluate-acceptance --split-preflight-manifest experiments/melato_corpus_manifest.json`
- `--raw-checkpoint-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/085e2b5-macro-keyhole-blend035/raw-checkpoints`
- `--output-dir /Users/tyf12/melato-corpus/fidelis/release-evidence/085e2b5-macro-keyhole-blend035/audition`

Measured runtime (`/usr/bin/time -l`):

- Wall-clock runtime: **`871.86 s`** (`638.86 s` user, `99.12 s` sys)
- Max RSS (`maximum resident set size`): **`2,493,136,896` bytes (`2.32 GiB`)**
- Peak memory footprint: **`3,994,275,416` bytes (`3.72 GiB`)**, **`0` swaps**
- `RealeSR-general-v3` (`BSD-3-Clause`, `cleared_permissive`) `.bin` SHA-256: `01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`
- Source-split preflight recorded in `audition_receipt.json` confirmed `unique_source_hashes: 113`, `conflict_count: 12`, `unknown_hash_count: 14`, `error_count: 0`, and `mac_keyhole_buttonhole` does not participate in the 12 manifest cross-split conflicts.

## 2. Case results and guarded-vs-raw distinction

### `mac_keyhole_buttonhole` (`macros`, `3024×4032 → 12096×16128`, `195.1 MP`)

- Source: `cc0_wikimedia_english_tailoring_lapel.jpg` (`CC0-1.0`, file SHA-256 `4803f03a56a3872a8a92f2a7a4ca72e5921882f386641a4ce3daa63d5d91afcf`, pixel SHA-256 `880f34d83b502864aa6d566e0252e500d37798fa6e3254bdedab6a6ec7f21a4e`).
- Guarded composition: declares `purl_stitch` (`kind: seam`, `role: hard_contour`, `policy: preserve`, `rect: [4840, 6936, 2660, 1936]`, `locked_fraction: 0.026398`) and zero `texture_allowed` ROIs. Under the fail-closed unknown-region and explicit-lock invariant (`AGENTS.md`), guarded `candidate_4x.png` remained bitwise equal to `bicubic_4x.png` (`sha256: f9c20e8f7c3cdb3711fadb6243c1a2bb3dbf1222c7543d5459e8ff982fb582b2`, `205,573,090` bytes), proving exact base/ROI preservation rather than unguarded raw stitch texture quality.
- **Automated outcome**: **`PASS_MATERIAL_DETAIL`** (`failure_reasons: []`):
  - **Drift screening**: `PASS` (`190,512` blocks evaluated, `0` flagged, `max_block_shift_px: 0.0`, `min_block_coherence: 1.0`, `locked_pixel_mismatches: 0`; `purl_stitch` `candidate_edge_coherence: 1.0`, `candidate_max_abs_diff: 0`, `candidate_mean_abs_diff: 0.0`).
  - **F2 interior texture**: `interior_texture_variance_ratio: 1.0`, `interior_midband_energy_ratio: 1.0`, `interior_pixel_count: 107,299,472`, `passed: true`.
  - **F3 oversharpening restraint**: `contour_overshoot_mean: 0.0`, `contour_overshoot_p95: 0.0`, `contour_overshoot_frac: 0.0`, `contour_nyquist_to_midband_ratio: 0.02507`, `contour_nyquist_gain_vs_bicubic: 1.0`, `contour_pixel_count: 1,193,062`, `passed: true`.
  - **F4 fabric/hardware**: `fabric_rois_evaluated: 0`, `hardware_seam_rois_evaluated: 1`, `locked_pixel_mismatches: 0`, `passed: true`.
- Raw unguarded pass (`raw_candidate.npy`, `585,252,992` bytes, `pixel_sha256: 138bdabb17a3af03e76b4b9118ffe51c2ed5f06788f9c7653efadc69b0acc338`) is preserved separately from `bicubic_base.npy` (`585,252,992` bytes, `pixel_sha256: 965c155d667d511dbc006e37b832749749fef71d3042f116d858e7664fb7d6eb`).

### Acceptance & PNG integrity verification

- Both full-frame PNGs (`12096×16128`) and all 8 `100%` / `200%` crop PNGs passed `fidelis.studio.png.inspect_cached_generated_png(..., verify_crc=True)` with `iend_complete: True`.
- `audition_receipt.json` records `code_sha: "085e2b5bbdae3a7da99071ae75a88b6fb4d774c6"`, `working_tree_dirty: false`, `evidence_scope: "unfrozen_diagnostic_no_human_review"`.
- `acceptance_summary.json` reports `overall_status: "failed"` (`blocking_reasons`: `incomplete_reproducibility_receipt`, `calibration_recipe_not_frozen`, `split_contamination_detected`, `incomplete_held_out_category_coverage`, `comparator_threshold_not_met`, `category_threshold_not_met`; `ballots: []`).
- Remaining on-disk non-conflicted calibration source `tex_charmeuse_satin` (`5588×7231 → 22352×28924`, `646.5 MP`, `satin_sheen` `texture_allowed` ROI) remains deferred on this `8 GB` RAM host (`RestorationRunner.run()` + `audition.py` hold up to four full-frame `1.81 GiB` arrays concurrently alongside `9.64 GiB` `MultiDiffusionTiler` memmaps and multi-GiB PNG/checkpoint artifacts).

## 3. Private off-repo evidence index

Evidence root: `/Users/tyf12/melato-corpus/fidelis/release-evidence/085e2b5-macro-keyhole-blend035/`:

| File relative to evidence root | Bytes | SHA-256 |
| --- | ---: | --- |
| `audition/audition_report.json` | 12748 | `26cae70447ca4e6f951cb058bdd348864864074dbe535fc8447d5678be53053c` |
| `audition/audition_receipt.json` | 1055 | `fa259ad23c938a468cc4673d07fbe42dbffb10dea9674900bf8a8710b5cb0990` |
| `audition/acceptance_summary.json` | 59024 | `68443c243036c64877a4e03eaa80d370b8833885baafec54a5eaec60dece09c3` |
| `audition/audition_report.html` | 8605 | `4ba73c0c311b81b1c7bb1a4f7b0b95a24582b4354311b5b6371cea5a312bbf70` |
| `audition/blind/blind-ballot.json` | 773 | `183f21253d79cac6fa1e2c34051e36a439c35d38ebfe5dbe786e116103c1f063` |
| `audition/blind/blind-answer-key.json` | 721 | `ad206009116f9623d6dd73222d9790c40bfe182ff1a76c1661814b748b9aafb5` |
| `audition/cases/mac_keyhole_buttonhole/candidate_4x.png` | 205573090 | `f9c20e8f7c3cdb3711fadb6243c1a2bb3dbf1222c7543d5459e8ff982fb582b2` |
| `audition/cases/mac_keyhole_buttonhole/bicubic_4x.png` | 205573090 | `f9c20e8f7c3cdb3711fadb6243c1a2bb3dbf1222c7543d5459e8ff982fb582b2` |
| `raw-checkpoints/mac_keyhole_buttonhole/checkpoint_receipt.json` | 3644 | `13a3b79b7afdc03edd9560dee973e7f8d1ec4b49342f18bd6f4f0e207b17fc19` |
| `raw-checkpoints/mac_keyhole_buttonhole/raw_candidate.npy` | 585252992 | `cbfb700644008cd61ee7080d6a8a5fe5a2fd798b8fbe367e98cd4dc6e4570585` |
| `raw-checkpoints/mac_keyhole_buttonhole/bicubic_base.npy` | 585252992 | `2b4824b975837859e7cc8faf2c57714b251d56a92f6be179031b64eb8b79cad5` |
