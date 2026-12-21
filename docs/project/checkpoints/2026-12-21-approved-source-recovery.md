# Further exact approved-source recovery · #186

Recovery base `a64986afd2590a067999ecf4ea0fe2446fb99dbd`. Restored two existing
approved originals from Wikimedia publisher URLs without rescaling/substitution:

| Case | Dimensions | Bytes | Exact manifest SHA-256 |
| --- | --- | --- | --- |
| `tex_cotton_twill_chino` (calibration) | 4351×2854 | 4,004,659 | `eca7ad1ab4f540d9efbcd2b37eeb86a705ad8b96be63ba7ed63ce3c6541cc55f` |
| `tex_held_suede_nap` (held-out) | 2222×1313 | 373,846 | `f92925a231c11d7d1c5a3ec33e9d55d7a4b4ba7296bd083ed8db84d8118bbd83` |

Both passed SHA and decoded-dimension verification against the existing fixed
manifest before storage. Their publisher metadata/URLs are retained in the
recovery receipt. No model inference, held-out visual evaluation, tuning, split
change or new corpus-slot fill occurred.

Private evidence:
`/Users/tyf12/melato-corpus/fidelis/release-evidence/a64986a-approved-source-recovery/`:
`recovery-results.json`, `current-file-audit.json`, and `artifact-index.json`.
The subsequent complete file audit independently verifies **7 local sources**:
4 calibration and3 held-out. All7 hashes and decoded dimensions match the manifest.
This supersedes the prior current-host count5, not the historical audit itself.
Of46 declared-available cases,39 files remain absent here;14 other slots remain
unfilled. Corpus completeness and source-isolation gates remain blocked.

The remaining7 Wikimedia requests returned **HTTP429 Too many requests**:
jacquard, Chantilly lace, woven neck label, debossed leather stamp, twin-needle
topstitch, keyhole buttonhole and tinted sunglasses. No retry was made for those
requests; no substitute bytes were saved. Defer further publisher requests and
use a bounded, paced recovery attempt later, respecting any Retry-After response.
Do not interpret rate limiting as a rights or image-quality failure.

The download cap was64MiB per source with a512MiB disk guard. New files total
4,378,505 bytes. The large twill source must not trigger an automatic198.7MP
inference/replay under constrained host resources; its recovery alone is evidence
availability. Retain all existing acceptance criteria and human/device/owner gates.
