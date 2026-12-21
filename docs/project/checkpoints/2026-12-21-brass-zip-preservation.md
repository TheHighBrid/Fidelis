# Brass-zip native-grid preservation diagnostic · #180

Executed on clean `main` `8240e214e45cab6c2b9ae6f77eefdcc8b3f55609`:
actual Apple M1 local RealeSR-general-v3 NCNN Vulkan inference, blend0.35,
existing protocol/seed20261110, calibration split and native4× scale. Model bin
SHA-256 `01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`.
No criteria or manifests changed.

Recovered source `mac_two_way_brass_zip`:1066×1600,720,888 bytes, exact approved
SHA-256 `eeba1bc9b22e31368d2274bbe525633f52d9ac5cfd6cd63cc7ba4da03ae983ba`.
Wikimedia original `File:Zipper_(25761145875).jpg` returned CC0 metadata.
Recovery receipt `/Users/tyf12/melato-corpus/fidelis/brass-zip-recovery-receipt.json`.

Used `scripts/audition-melato.py --manifest experiments/corpus_manifest.json
--master-root /Users/tyf12/melato-corpus/fidelis --split calibration
--select-id mac_two_way_brass_zip --backend realesrgan_ncnn
--model-id RealeSR-general-v3 --detail-blend-weight 0.35 --blind-split calibration
--evaluate-acceptance --split-preflight-manifest experiments/melato_corpus_manifest.json`
with separate raw checkpoint/output directories. Exit0, inference executed;
`/usr/bin/time -l`:72.61 s wall,573,816,832 bytes max RSS,
211,747,848 bytes peak memory footprint,zero swaps. Disk guard512MiB did not fire.

Output **4264×6400**. Guard preserves `zip_teeth` rect `[1704,2752,2132,576]`;
independent exported-PNG ROI comparison checks **1,228,032 pixels,zero mismatches**.
The entire candidate PNG is byte-identical to the bicubic baseline. This case
contains no texture-allowed ROI, so the result demonstrates conservative
preservation, **not visible model enhancement, recovered lettering, or improved
hardware realism**. Automated `PASS_MATERIAL_DETAIL` and drift PASS (26,800 blocks,
zero flagged) must be interpreted within that limitation. No human review exists.

Private evidence root:
`/Users/tyf12/melato-corpus/fidelis/release-evidence/8240e21-brass-zip/`.
Separate files `audition/cases/mac_two_way_brass_zip/candidate_4x.png` and
`bicubic_4x.png` each contain66,756,791 bytes and SHA-256
`2dec67c5e44bba89412ca6be796bcb96f2533609bdf0f26246248ecf7ce2d4ed`.
Raw NPY checkpoints, reports, randomized calibration ballot/separate answer key,
resource/execution logs, guard receipt and `protected-pixel-check.json` are retained;
`artifact-index.json` binds actual sizes/hashes. Regenerated evidence has new
provenance and is not a recovered historical output collection.

Overall release acceptance remains failed; recipe/corpus freeze, source-split
conflicts (12 conflicts,14 unknowns), held-out/human/device qualification and final
owner approval are unresolved. Preserve region policy and thresholds. Next
recovery/evaluation should include an approved image with both texture-allowed
and explicitly protected areas to exercise selective enhancement together.
