# Mixed enhancement and explicit protection · #182

Clean composition commit `0dde024` (merged PR181). Reused raw/base NPY files
from real local RealeSR-general-v3 NCNN blend0.35 inference on clean `8ca0c6b`,
the recovered exact-hash cashmere calibration source. Both NPY input file hashes
were checked against their generation receipt before use. **No new inference**
was executed and no historical output equivalence is asserted.

Predeclared integration criteria used the production
`fidelis.engine.restoration_runner._compose_guarded_streaming` with normal blend
defaults and Sobel heuristic, existing fabric rectangle `[404,540,1892,2520]`
texture-allowed and explicit lock `[800,1000,200,200]` inside it. This is a separate
region-control integration diagnostic, not a corpus annotation or criterion change.

Measured result at native **2700×3600**:

- All **40,000 protected pixels** equal the bicubic base exactly, zero mismatches.
- All **4,952,160 unknown pixels** outside the fabric rectangle equal base exactly.
- **4,357,243 unlocked fabric pixels** differ from base, confirming nonzero model
  contribution remains while the overlapping explicit lock takes precedence.
- Exported PNG round-trip matches the composed uint8 array exactly.
- Composition, checks and export elapsed10.520 s; this includes no inference and
  is not a model runtime benchmark. No peak-memory measurement was made.

Evidence root:
`/Users/tyf12/melato-corpus/fidelis/release-evidence/0dde024-mixed-cashmere/`.
The input generation receipt and NPY paths/hashes, region policy, actual guard/drift
reports and exact checks are recorded in `integration-receipt.json`. Separate files:

| File | SHA-256 |
| --- | --- |
| `bicubic-base.png` | `de8f57f5b27339ce45ff2761c3ac2adc65c09c8106024ea39427963597bf687e` |
| `raw-model-output.png` | `0fab27c85d3287f57672a6cf0df752fbf2f2f9e9ffcd07e955ad9327f84cb359` |
| `mixed-export.png` | `25c260f06ea4ef286e4d022795b6897434119de507cffc6a1677969041598653` |
| `integration-receipt.json` | `70ed6fd93670e8183fe060a61faa2ee97cf9ab2169f0aaeb7437aa965e679def` |

`artifact-index.json` binds sizes and hashes. This verifies pixel-level selective
composition and export using an actual model output. It is not a clean-install UI
test, human realism/colour review, held-out quality certification, or release
approval. Existing corpus/split/freeze, model/device, human and owner gates remain
open; prior overall release acceptance is still failed. Do not infer visual
enhancement quality merely from nonzero changed pixels.
