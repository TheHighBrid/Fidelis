# Exact cashmere source recovery and current-main comparison · #176

Executed actual local RealeSR NCNN inference on clean `main`
`8ca0c6b24db373ae45ee6512024e80450d8498da` after its platform CI passed.
The historical `/Users/tyf12/melato-corpus` folder was absent on this host.
Recovered the approved CC0 cashmere source from Wikimedia's original image URL;
119,471 bytes, 675×900, matching the existing manifest SHA-256 exactly:
`6af1b25db499aad3dc1271805ad2098a6f26175f9dd8eb4e054a0fc33b43c2fc`.
Publisher metadata again identifies CC0. Recovery receipt:
`/Users/tyf12/melato-corpus/fidelis/cashmere-recovery-receipt.json`.

Rebuilt `tex_cashmere_cable_knit` calibration comparison using the previously
tested detail blend 0.35, RealeSR-general-v3, texture guard, native 4× scale,
existing protocol and seed 20261110. Used `scripts/audition-melato.py` with
`--split calibration --select-id tex_cashmere_cable_knit --backend realesrgan_ncnn
--model-id RealeSR-general-v3 --detail-blend-weight 0.35 --blind-split calibration
--evaluate-acceptance --split-preflight-manifest experiments/melato_corpus_manifest.json`
and separate raw checkpoint/output directories. Model bin SHA-256:
`01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`.

Invocation exited 0, inference executed. Both separate PNGs are 2700×3600;
case outcome **PASS_MATERIAL_DETAIL**, drift PASS, 9,605 blocks, zero flagged,
maximum shift 0 px, minimum coherence 0.9529. Interior texture, halo restraint,
weave and geometry gates all pass. No explicit locked ROI exists, so zero locked
mismatches does not establish protection. No human reviews were submitted.
Wall time and peak memory were not independently instrumented for this rebuild.

Evidence root:
`/Users/tyf12/melato-corpus/fidelis/release-evidence/8ca0c6b-cashmere-recovered/`.
`artifact-index.json` records actual file hashes/sizes, including raw NPY files,
reports, separate full-resolution baseline/candidate, crops, randomized calibration
ballot and separate answer key. These are regenerated files with new provenance,
not recovered historical outputs or an equivalence claim.

| File | SHA-256 |
| --- | --- |
| `audition/cases/tex_cashmere_cable_knit/candidate_4x.png` | `cb689b19f9dcf5f6b9671db19c074e5b212002470ae72e7d36d1d73334785715` |
| `audition/cases/tex_cashmere_cable_knit/bicubic_4x.png` | `3e0678109f9ffd6bca56b13b2b43fe766408b7d950fdd94b28791c4f2218a9ef` |
| `audition/audition_receipt.json` | `6fee0d0386b904586ece2221a65e6edba35ed5e378547260714bcaaa6fc983b4` |

Overall acceptance remains **failed**. Source split audit still has 12 conflicts
and 14 unknowns across 113 hashes. Recipe/corpus freeze, complete held-out
evaluation, human review, physical-device and final approval gates remain open.
Only this source and its new comparison were restored; the historical evidence
collection remains absent. Next recover additional approved inputs by their pinned
identities before rebuilding any further evidence; never relabel regenerated
artifacts as historical or weaken corpus/split criteria.
