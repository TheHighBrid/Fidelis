# Cashmere calibration failure and bounded local texture feasibility

Issues: #152 (local texture feasibility), #153 (cashmere diagnostic).
Executed clean `main` `32eab0f3c198263a5f0dae36f2b433b37f20d706`, after
PR #150/#151 merged. This is additional evidence, not a frozen release candidate.
The historical release manifest remains `merged_to_main: true`; integration does
not certify the current quality recipe or confer final owner approval.

## Actual full-resolution cashmere run

On Apple M1, 8 GB unified memory, existing NCNN Vulkan runtime and cleared
`RealeSR-general-v3`, executed `scripts/audition-melato.py` using
`experiments/corpus_manifest.json`, `--split calibration --select-id
tex_cashmere_cable_knit --backend realesrgan_ncnn --model-id RealeSR-general-v3
--detail-blend-weight 1.0 --blind-split calibration --evaluate-acceptance`, with
raw checkpoints and the additional Melato source-split preflight manifest.
The existing protocol and criteria were unchanged before/after evaluation.

Source: existing CC0 cashmere photograph, `675×900`, SHA-256
`6af1b25db499aad3dc1271805ad2098a6f26175f9dd8eb4e054a0fc33b43c2fc`.
Model `.bin` SHA-256:
`01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`.
Full candidate and bicubic baseline are separate `2700×3600` files, with no
resizing workaround. Raw candidate/base NPY files each contain 29,160,128 bytes.

Outcome: **FAIL_SHARPENING_ONLY**, with failure reasons
`oversharpening_halo_ringing` and `geometric_drift`. Interior variance ratio
1.646589 and midband ratio 1.734504 pass; weave energy ratio 1.044555 passes.
Contour overshoot fraction 0.092498 fails. Drift screening flags 6/9,605 blocks,
maximum shift 5 px; the yarn ROI itself reports zero shift and coherence 0.9407.
These are automated diagnostics, not a human finding of photographic realism.
No explicit locked ROI exists in this case, so zero locked mismatches does not
establish an additional protection test.

The complete invocation exited 0 in **38.214 seconds**, sampled peak parent plus
child RSS **497,254,400 bytes** (2-second sampling, not OS high-water proof).
The resource guard did not trigger (free disk minimum 512 MiB, available memory
minimum 256 MiB). Inference executed locally; no paid or remote fallback.

Private evidence root:
`/Users/tyf12/melato-corpus/fidelis/release-evidence/32eab0f-cashmere-realesr/`.
`artifact-index.json` binds actual files, sizes and hashes. Key entries:

| File relative to evidence root | SHA-256 |
| --- | --- |
| `audition/cases/tex_cashmere_cable_knit/candidate_4x.png` | `ff9022ac2b9f5be3c8a1dfe7828eb018ab0b660a33609189ef0420d51b6f9988` |
| `audition/cases/tex_cashmere_cable_knit/bicubic_4x.png` | `de8f57f5b27339ce45ff2761c3ac2adc65c09c8106024ea39427963597bf687e` |
| `audition/audition_report.json` | `26c486f1d080f56751dc94cbfa9fce8444f03b4b1de585fde89ca90650591465` |
| `execution-receipt.json` | `13d8d9da74c1e1496514b91be2a5eeb9d414378ef13dac3855600b98c599e31e` |

Randomized calibration pair, separate answer key, native crops and HTML report
are saved under `audition/`; seed 20261110. No reviewer responses exist.
Overall acceptance remains failed: this recipe fails its diagnostics and also
lacks frozen recipe/corpus lock/human ballots; source preflight retains 12
cross-split conflicts and 14 unknown hashes. The corpus remains 46/60.

## Smaller diffusion alternatives: preflight only

Investigated free local MPS/CPU alternatives, without changing the SDXL gate:

- Standard SD1.5 fp16 split plus TAESD needs 1,975,096,393 weight bytes.
  Its core-Comfy loader compatibility is source-level research, not execution.
- [Segmind Tiny-SD publisher snapshot](https://huggingface.co/segmind/tiny-sd/tree/cad0bd7495fa6c4bcca01b19a723dc91627fe84f)
  needs 1,062,108,664 selected bytes. Its three-block, no-midblock UNet is not an
  ordinary SD1.5/SDXL Comfy drop-in. A proposed fp16 derivative would require
  conversion working memory and actual source/derived hashes before use.
  The publisher declares CreativeML OpenRAIL-M and RealisticVision ancestry;
  this research does not grant production licensing clearance.
- SDXL Turbo fp16 needs 6,938,081,905 bytes, beyond current disk headroom.

Created a separate experimental environment (Diffusers 0.35.2, Transformers
4.57.1, Accelerate 1.11.0), reusing the existing Torch 2.15.0 installation;
MPS is available. No diffusion weights were downloaded, converted or executed.
Five task-created disposable installer environments were removed after ownership
and active-process checks; source archives, wheels, receipts, model files and
image evidence were retained. Disk rose from 354,222,080 to 1,559,293,952 bytes,
then fluctuated with host activity. After environment preparation, one recorded
sample was 1,200,263,168 free disk bytes, 1,067,319,296 available RAM bytes and
3,284,860,928 swap-used bytes. FP32 load plus fp16 conversion of Tiny-SD's UNet
can exceed that RAM headroom before inference. Stop at preflight; this is a
resource limitation, not a model-quality failure. Resource/environment evidence
is private under `release-evidence/tiny-sd-feasibility-20261128/`.

Next independent work: investigate a conservative cashmere calibration recipe
against these unchanged gates, preserving this rejection. Do not promote it
based on texture energy alone. Resume diffusion only with measured sufficient
local resources or an already authorized local worker. Human/device/corpus and
final creative/production approval remain separate; no broad owner handoff is
being asserted.
