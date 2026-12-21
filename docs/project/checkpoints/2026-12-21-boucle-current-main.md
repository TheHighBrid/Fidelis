# Restored bouclé full-resolution calibration · #178

Clean execution commit: `ec28d84cfc170e7fd84567b15f420b324faf2e02`.
Actual Apple M1 local NCNN Vulkan inference, RealeSR-general-v3 bin SHA-256
`01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`.
Fixed before evaluation: blend0.35, existing protocol, 4× native scale,
calibration split, seed20261110, texture guard, separate bicubic baseline.
No acceptance thresholds or manifests changed.

Approved public-domain source `tex_boucle_tweed`, 895×677, restored from
Wikimedia `File:Boucle_fabric.jpg`, 990,549 bytes, exact manifest SHA-256
`8f8cae1fb04202a28a9a92a616e70eeefc33ed1d288aa83fa2bb5bad0c1ab765`.
Publisher metadata again identifies Public domain. Source recovery receipt:
`/Users/tyf12/melato-corpus/fidelis/boucle-recovery-receipt.json`.

Ran `scripts/audition-melato.py` with `--manifest experiments/corpus_manifest.json
--master-root /Users/tyf12/melato-corpus/fidelis --split calibration
--select-id tex_boucle_tweed --backend realesrgan_ncnn --model-id RealeSR-general-v3
--detail-blend-weight 0.35 --blind-split calibration --evaluate-acceptance
--split-preflight-manifest experiments/melato_corpus_manifest.json`, plus raw
checkpoint/output directories under the evidence root below. `/usr/bin/time -l`
measured **35.15 s wall**, **623,017,984 bytes maximum RSS**, **640,484,504 bytes
peak memory footprint**, zero swaps. Exit0, `inference_executed: true`.

Case outcome **PASS_MATERIAL_DETAIL**. Drift PASS: 9,520 blocks, zero flagged,
maximum shift0 px, minimum coherence0.9327; ROI coherence0.9897. Interior variance
ratio1.130036 and midband ratio1.082876 pass. Halo overshoot fraction0.022333
passes. Weave orientation0.988365, FFT coherence0.998667 and energy ratio1.000979
pass. No explicit locked ROI exists; zero locked mismatches is not a protection
test. These automated screens do not establish human texture/colour realism.

Evidence root:
`/Users/tyf12/melato-corpus/fidelis/release-evidence/ec28d84-boucle/`.
Separate RGB PNGs independently verified at **3580×2708**:

| File under `audition/cases/tex_boucle_tweed/` | SHA-256 |
| --- | --- |
| `candidate_4x.png` | `bbdb676c3dcee6944d3c0a0af2e48fb097ac6e3ce485e7d3c19524209491d841` |
| `bicubic_4x.png` | `73b34316f299421b967e28e1a380b47fb4bc62574d97f85e3a748176af8a1148` |

`artifact-index.json` binds report, resource log, execution log, raw NPY
checkpoints, native crops, randomized calibration ballot and separate answer key.
No human responses exist. Overall acceptance remains **failed**: recipe/corpus
freeze and human/held-out coverage remain incomplete; source preflight still has
12 conflicts and14 unknown hashes across113 hashes. This rebuild has new
provenance and does not recover or certify historical outputs. Full corpus,
device, model qualification and final owner approvals remain open.
