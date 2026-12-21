# CPU-only Vega feasibility · #192

Base `23f7e4b1b10bc96fc49766f35222407cdc4f6475`, independent follow-up to
[#190](https://github.com/TheHighBrid/Fidelis/issues/190). PR #191 remains unchanged
while its CI completes. Existing acceptance criteria and corpus splits are fixed.

## Different configuration, one submission

Reused the verified checkpoint, pinned core and native512 calibration crop from
[the worker checkpoint](2026-12-21-vega-local-worker.md). No model download,
held-out evaluation, paid node/service or external image transfer occurred.
Pinned core sets MPS to shared-memory mode and initially places UNet there;
CPU-only loading therefore tests a different device path from the earlier attempt.
Actual flags: `--cpu --fp16-unet --fp16-text-enc --cpu-vae --fp32-vae
--cache-none --disable-smart-memory --disable-pinned-memory --offline
--disable-all-custom-nodes`, bound `127.0.0.1:8188`.

Predeclared limits: pressure>=4, available RAM<128MiB, free disk<1GiB,
RSS>5.5GiB, or300seconds. Initial pressure1 and free disk>2GiB were required.
Existing worker preflight validated the live graph before one submission.
Prompt `ea967c92-7b45-4a74-a4bc-e5db3ca66c92`: same seed20261110,
512square,3steps,CFG4,Euler/normal,denoise0.15. Distinct output prefix is recorded.

## Actual result: disk guard stopped execution

Worker reports fp16 text encoder loading1560.80MB, VAE CPU float32 loading319.11MB;
UNet weights fp16 with manual cast float32. There is no completed sampler/output.
At13.2768seconds after submission, free disk was898,740,224bytes, pressure2,
available RAM1,577,140,224bytes, RSS1,666,433,024bytes (also sampled peak).
Guard issued `/interrupt`; worker log confirms global interrupt. The endpoint
returned a response the JSON-reading client could not parse; raw response bytes
were not retained.
This is not proof the interrupt failed. Owned worker then terminated (exit-15).
Total startup/preflight/execution/shutdown20.376seconds; localhost8188 closed.

No successful history or generated texture exists. Disk consumption cause was
not isolated; do not label it checkpoint size, swap, OOM or model incompatibility.
This attempt gets farther than the earlier critical-pressure stop but does not
establish CPU denoising fit, GPU evidence, quality, licensing or release acceptance.

## Retained evidence and next action

Private directory `/Users/tyf12/.local/share/fidelis/experimental-sdxl-vega/cpu-denoise-evidence/`
contains configuration, guard source, graph, preflight, submission, full worker log,
and14-sample execution receipt. `evidence-index.json` binds8 artifacts by SHA-256.
Do not retry automatically. Current host disk headroom must be restored/verified
through disposable-cache inspection before any further model experiment; retain
checkpoints, original assets, runtime and image evidence. F06 remains open.
