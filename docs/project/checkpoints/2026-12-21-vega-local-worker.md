# Pinned local Vega worker: VAE execution and interrupted denoising · #190

This is an **experimental SDXL-family component/device investigation**, not a
production backend promotion, full F06 quality pass, or model distribution clearance.
Existing acceptance criteria and held-out splits remain unchanged; only an existing
cashmere calibration source was used. No paid service/GPU or API node was used.

## Prepared and verified

- Publisher `segmind/Segmind-Vega`, immutable revision
  `7714c4363e5856ff974a4f4b068e8691f26d0b40`, single checkpoint3,293,395,670 bytes,
  SHA-256 `94762e983e5942056be73c5c1d4464b8ffa1ada500b4fef1267550e2447953ce`.
- ComfyUI source `1f13e29b267f051b84e5c5476ee7a65badb28288`; downloaded source
  archive13,017,580 bytes, SHA-256
  `e3a2e8be29ab1975cb3457a6b8b4f04d5135396eac9ce87bcc161c36fa4c3ed2`.
  Core source explicitly detects/registers Segmind_Vega as an SDXL derivative;
  no custom node pack was installed. This is not Tiny-SD or SD1.5 relabeled SDXL.
- Isolated task environment reuses existing Torch2.15.0; Python3.12.16, Apple M1
  8GB unified memory, MPS available. Exact installed distributions are saved.
  Task-owned full installer was stopped before completing its large template-media
  dependency downloads; API environment excludes workflow-template assets.
  Worker logs disclose the missing-template warning. Actual API graph execution
  worked; this is not a verified complete graphical installation.
- Bound only `127.0.0.1:8188`, custom nodes and paid API nodes disabled, flags
  `--fp16-unet --cpu-vae --fp32-vae`. Worker is **stopped** after the guarded attempt.
- Publisher card declares Apache2.0 but includes SDXL/teacher ancestry and no
  separate LICENSE file. Pinned card and upstream SDXL RAIL++ terms retained;
  do not infer commercial packaging clearance solely from metadata.

## Actual VAE-only encode/decode

Extracted `first_stage_model.*` tensors from verified checkpoint into a separate
167,333,134-byte VAE safetensors file, stripping that exact prefix with no dtype
conversion. Extraction receipt binds source/derived hashes. Native512×512 crop
`[81,194,593,706]` from approved675×900 cashmere source (SHA
`6af1b25db499aad3dc1271805ad2098a6f26175f9dd8eb4e054a0fc33b43c2fc`), no resizing.

Existing worker preflight verified live classes/model choice and computed graph
SHA `8bd3851ae1c0c219753cfad60295e8dc076ec41b95745c4210064b314e371aab`.
Bundle family is `other`: **VAE-only, not SDXL denoising**.
Prompt `a88be88f-4b7f-4701-9b5c-91bdb628be5d` completed successfully;
worker reports16.52s, client18.219s. Actual VAE device CPU, dtype float32.
Separate source and VAE-roundtrip RGB PNGs verify512×512. Pixel diagnostic:
261,793 pixels differ, mean absolute channel difference6.57722, max61.
These differences are not a perceptual quality score or fidelity approval.

## Denoising attempt: no completed generated texture

Preflight validated standard core CheckpointLoaderSimple/CLIPTextEncode/VAE/
KSampler/SaveImage graph, SHA
`60da28579cec9648b4bd967a800501006ec88802763781b0dfb3d33a92ce8218`.
Fixed before submission: native512, seed20261110, batch1, Euler/normal,
3 steps, CFG4, denoise0.15; prompts retained verbatim in exported graph.
Prompt `89eb9801-3f36-4876-b58b-ce303cdcbf87` was submitted once.

During checkpoint loading, guard observed **critical macOS memory pressure4**,
available RAM673,890,304 bytes and disk3,054,366,720 bytes. It interrupted and
terminated only the owned worker after2.225s. No sampler completion, generated
texture, protected composition, or denoising quality result exists. This is a
controlled interruption under the then-current host load, not proof of an OOM,
a completed MPS inference, or that this model can never fit on an8GB device.
No uncertain submission was repeated. Guard receipts preserve all samples.

## Evidence and next action

Private root `/Users/tyf12/.local/share/fidelis/experimental-sdxl-vega/`:
`download-receipt.json`, `provenance/` model card/upstream terms/environment,
`vae-roundtrip-evidence/` original/roundtrip/graph/preflight/history/pixel receipts,
`denoise-evidence/` graph/preflight/submission/resource receipt, and `worker.log`.
`evidence-index.json` hashes20 files. Standard disposable pip-cache purge reclaimed
cache space; prepared wheels, original runtimes, model files and image evidence
were not removed. No credentials/remote image upload were required for inference.

Next independent work: investigate a lower-residency component-loading or CPU
configuration and its real resource budget before another explicitly different
attempt. Keep current guards; do not retry the same submission automatically.
Full SDXL-family denoising, region composition, quality, licensing/distribution,
corpus, human/device and final owner gates remain open.
