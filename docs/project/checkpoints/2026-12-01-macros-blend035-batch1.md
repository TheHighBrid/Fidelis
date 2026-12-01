# Macro `RealeSR-general-v3` (`blend0.35`) calibration diagnostic · 2026-12-01

Parent task: `F13` / `MEL-66`.
Executed on clean commit `2aa88e42c891546b59590806eeeab96a8f35cadc` (`working_tree_dirty: false`) on Apple M1 (`Darwin arm64`, `8 GB` unified RAM) at `$0` API cost, and verified against `main` (`0cfa258`). This is an unfrozen two-case calibration diagnostic on non-conflicted CC0/PD macro calibration cases (`mac_woven_neck_label` and `mac_twin_needle_topstitch`), not a frozen release candidate, held-out quality pass, or human review approval.

## 1. Execution scope and preflight

- Cases selected from `experiments/corpus_manifest.json` (`--master-root /Users/tyf12/melato-corpus/fidelis`):
  - `mac_woven_neck_label` (`macros`, `calibration`)
  - `mac_twin_needle_topstitch` (`macros`, `calibration`)
- Model: `RealeSR-general-v3` (`realesrgan_ncnn_vulkan`, `BSD-3-Clause`, `cleared_permissive`, `detail_blend_weight: 0.35`, `.bin` SHA-256 `01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`, `.param` SHA-256 `ce766e261369b911c3f3f607266380e6e6133e82699fed5e3b3afa07482c34c1`, `api_fee_usd: 0.0`).
- Source-split preflight recorded in `audition_receipt.json` confirmed `unique_source_hashes: 113`, `conflict_count: 12`, `unknown_hash_count: 14`, `error_count: 0`, and neither selected macro case participates in the 12 manifest cross-split conflicts.

## 2. Case results and guarded-vs-raw distinction

### `mac_woven_neck_label` (`macros`, `3236×2000 → 12944×8000`, `103.5 MP`)

- Source: `cc0_wikimedia_bonnet_label.jpg` (`CC0-1.0`, SHA-256 `9443dcb665147adbaea925eed9e617ea63ebdae8f2e15bb4c5ab7d8bd7b84fec`).
- Guarded composition: declares `woven_brand` (`kind: logo`, `role: hard_contour`, `policy: preserve`, `rect: [648, 1760, 11648, 4000]`, `44.99%` locked) and zero `texture_allowed` ROIs. Under the fail-closed unknown-region and explicit-lock invariant (`AGENTS.md`), guarded `candidate_4x.png` remained bitwise equal to `bicubic_4x.png` (`sha256: e632c0835c1e808ef7836ef917535bdd55bf7986497311f8bcff2b491d6b673c`, `237,661,219` bytes), proving exact base/ROI preservation rather than unguarded raw logo texture quality.
- **Automated outcome**: **`PASS_MATERIAL_DETAIL`** (`drift: PASS`, `101,250` blocks evaluated, `0` flagged, `0.0 px` max shift, `min_block_coherence: 1.0`, `locked_pixel_mismatches: 0`, `woven_brand` `candidate_max_abs_diff: 0`).
- Raw unguarded pass (`raw_candidate.npy`, `310,656,128` bytes, `pixel_sha256: 4b968b81ba68c92961bf4d030b9287586b8fa12e9165e213e67b7e1b01dacf63`) is preserved separately from `bicubic_base.npy` (`310,656,128` bytes, `pixel_sha256: 1fae07397d4bc0e3ad9c4e32564c4b8463b0c80ed4f9de769aefe46d68f6e5ca`).

### `mac_twin_needle_topstitch` (`macros`, `2200×3300 → 8800×13200`, `116.2 MP`)

- Source: `pd_wikimedia_lindbergh_shirt_p12.jpg` (`PUBLIC-DOMAIN`, SHA-256 `e24ef5af9d48e1ebce34900c50cf3a060d46c0700e9ba0688309659623c91bd2`).
- Guarded composition: declares `topstitch_holes` (`kind: seam`, `role: hard_contour`, `policy: preserve`, `rect: [4928, 660, 1584, 6600]`) and zero `texture_allowed` ROIs. Guarded `candidate_4x.png` remained bitwise equal to `bicubic_4x.png` (`sha256: b9b68ac2fd21678a3dc5c8f52739666c560cf0043101c83a75e001721ea5e0e2`, `90,317,111` bytes).
- **Automated outcome**: **`PASS_MATERIAL_DETAIL`** (`drift: PASS`, `113,575` blocks evaluated, `0` flagged, `0.0 px` max shift, `min_block_coherence: 1.0`, `locked_pixel_mismatches: 0`, `topstitch_holes` `candidate_max_abs_diff: 0`, `hardware_seam_rois_evaluated: 1` `PASS`).
- Raw unguarded pass (`raw_candidate.npy`, `348,480,128` bytes, `pixel_sha256: a65b460836eaac68efcb3dc55bd023b482ca01b0e395001889210c1364709beb`) is preserved separately from `bicubic_base.npy` (`348,480,128` bytes, `pixel_sha256: 1352f7ac0fd33d2ec61512b7169397d29a4591017f6cab3b8df7d9387f8d10a2`).

### Acceptance & PNG integrity verification

- Both full-frame PNG pairs and all 8 pairs of `100%` / `200%` crop PNGs passed `fidelis.studio.png.inspect_cached_generated_png(..., verify_crc=True)` with `iend_complete: True` and exact pixel dimensions.
- `audition_receipt.json` records `code_sha: "2aa88e42c891546b59590806eeeab96a8f35cadc"`, `working_tree_dirty: false`, `evidence_scope: "unfrozen_diagnostic_no_human_review"`.
- `acceptance_summary.json` reports `overall_status: "failed"` (`blocking_reasons`: `incomplete_reproducibility_receipt`, `calibration_recipe_not_frozen`, `split_contamination_detected`, `incomplete_held_out_category_coverage`, `comparator_threshold_not_met`, `category_threshold_not_met`).

## 3. Private off-repo evidence index

Evidence root: `/Users/tyf12/melato-corpus/fidelis/release-evidence/2aa88e4-macros-blend035-batch1/`:

| File relative to evidence root | Bytes | SHA-256 |
| --- | ---: | --- |
| `audition/audition_report.json` | 24213 | `f91f955851ed1b8303ca5e238a812570fa5bb4af994410381c66ec72ffc99375` |
| `audition/audition_receipt.json` | 1154 | `7f1e60e45efbd6658553ca67e2f989f680c4d7d6bda88cb822b862a5cca70360` |
| `audition/acceptance_summary.json` | 59724 | `ca328a8583d899e7d843e41647832e8e26fe952e944700dbb7590013655e65bf` |
| `audition/audition_report.html` | 14930 | `1be49309be519212602bd5e6206bed31237c052d6fbf30b0700a5094b6d7f952` |
| `audition/blind/blind-ballot.json` | 1389 | `3d3dbd0df065e5acf18a5c7c14985106eed68610f168385d65226c514775856f` |
| `audition/blind/blind-answer-key.json` | 1296 | `a58ab285f41ef3af05ff061ca592f9e68a42141b20d55343a4542bf4373f045d` |
| `audition/cases/mac_woven_neck_label/candidate_4x.png` | 237661219 | `e632c0835c1e808ef7836ef917535bdd55bf7986497311f8bcff2b491d6b673c` |
| `audition/cases/mac_woven_neck_label/bicubic_4x.png` | 237661219 | `e632c0835c1e808ef7836ef917535bdd55bf7986497311f8bcff2b491d6b673c` |
| `audition/cases/mac_twin_needle_topstitch/candidate_4x.png` | 90317111 | `b9b68ac2fd21678a3dc5c8f52739666c560cf0043101c83a75e001721ea5e0e2` |
| `audition/cases/mac_twin_needle_topstitch/bicubic_4x.png` | 90317111 | `b9b68ac2fd21678a3dc5c8f52739666c560cf0043101c83a75e001721ea5e0e2` |
| `raw-checkpoints/mac_woven_neck_label/checkpoint_receipt.json` | 3637 | `2cf3a462b7fa7e5054a67acadbf5a2d9853c274fcb02140039750fef17863d1b` |
| `raw-checkpoints/mac_twin_needle_topstitch/checkpoint_receipt.json` | 3653 | `27c778a08e8c132a7a06b77cf122d9691913d20e0e970bc3308d7b5cddc19f9d` |
