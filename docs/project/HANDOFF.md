# Fresh-context handoff

## Fresh current-main install · #194

[Checkpoint](checkpoints/2026-12-21-current-main-fresh-install.md): clean3bbf792
archive and22-wheel local install pass; real Fast_Fidelity/RealeSR output1324×1976
and regional export preserve588,000 locked and1,548,224 unknown pixels exactly.
ICC-tagged test base rejected, then explicitly normalized; inference not repeated.
API/install evidence only; quality/device/owner gates remain open.


## CPU-only Vega follow-up · #192

[Actual result](checkpoints/2026-12-21-vega-cpu-feasibility.md): one distinct
CPU-only fp16-weight attempt reached text/VAE loading, then disk guard stopped it.
No generated output; worker stopped. Restore verified disk headroom before another
model experiment; no automatic retry or quality/device acceptance.


## Experimental Vega local worker · #190

[Checkpoint](checkpoints/2026-12-21-vega-local-worker.md): pinned3.293GB genuine
SDXL-family checkpoint and core worker prepared; actual512×512 CPU VAE roundtrip
completed. Three-step denoising attempt stopped during checkpoint loading on
critical host memory pressure, with no generated texture or MPS success claim.
Worker stopped; receipts/graphs/hashes retained. Licensing and F06 quality stay open.

## Sixteen exact local originals

[Recovery checkpoint](checkpoints/2026-12-21-sixteen-restored-originals.md):14
public/CC0 sources and2 approved Melato portraits restored; all16 match fixed hashes
and dimensions.30 declared-available files remain absent plus14 unfilled slots.
The portraits retain calibration-exposure/repeated-diagnostic limitations; no
untouched eligibility or held-out evaluation claimed. Same-name wrong-hash
packaging candidate was rejected, not substituted.

## Seven exact local corpus originals · #186

[Recovery checkpoint](checkpoints/2026-12-21-approved-source-recovery.md): cotton
twill and held-out suede restored by exact identity;7 local files now verified,
39 declared-available files still absent and14 slots unfilled. Seven remaining
publisher requests rate-limited (HTTP429), deferred without retries. No new
inference/held-out evaluation or split change; readiness still blocked.

## Current-host freeze readiness

[Readiness checkpoint](checkpoints/2026-12-21-freeze-preparation.md):5 local
originals verified exactly, versus46 declared available and14 unfilled slots.
Actual file-validator and split-preflight remain blocked. Draft component recipe
is explicitly unfrozen; no corpus lock or held-out evaluation. Preserve current
comparator thresholds and source-isolation requirements.

## Mixed cashmere region-control diagnostic · #182

[Checkpoint](checkpoints/2026-12-21-mixed-cashmere-regions.md): reused verified
real model output, no repeated inference. Production composition preserves all
40,000 explicit-lock pixels and4,952,160 unknown pixels exactly while4,357,243
unlocked fabric pixels differ from base;2700×3600 PNG round-trip exact.
This establishes selective integration behavior, not human quality/release approval.

## Brass-zip preservation diagnostic · #180

[Checkpoint](checkpoints/2026-12-21-brass-zip-preservation.md): actual clean
`8240e21` inference,4264×6400 export,72.61 s,zero swaps. All1,228,032 protected
pixels match base exactly. Whole candidate equals bicubic because no region is
texture-allowed; this demonstrates preservation, not enhanced zipper detail.
Overall acceptance remains failed; no human approval claimed.

## Bouclé comparison rebuilt · #178

[Checkpoint](checkpoints/2026-12-21-boucle-current-main.md): approved source
recovered by exact hash; actual clean `ec28d84` RealeSR blend0.35 inference,
3580×2708 baseline/candidate, 35.15 s, 623 MB maximum RSS, zero swaps.
Calibration gates pass; overall acceptance remains failed. Separate raw outputs,
receipts and randomized review materials saved; no human approval claimed.

## Cashmere evidence rebuilt on current main · #176

[Recovery checkpoint](checkpoints/2026-12-21-cashmere-evidence-recovery.md): exact
approved source hash restored from Wikimedia; actual cleared RealeSR blend0.35
inference on clean `8ca0c6b`, separate 2700×3600 outputs/raw checkpoints/review
materials saved. Calibration diagnostic passes; overall acceptance still fails.
Historical artifact collection is absent, and regenerated files have new provenance.

## PR #174 numerical boundary correction

Large-ROI floating-point measurement retains reference float32 reductions after
independent review demonstrated a configurable verdict discrepancy. Bounded
integer diff/lock aggregation remains. The previous 76.7% memory claim is
withdrawn for this corrected revision; see the precision correction in
[checkpoint](checkpoints/2026-12-10-bounded-roi-drift-screening.md).

## Strip-bounded ROI drift screening · 2026-12-10

On `work/f13-bounded-roi-drift` (rebased onto `origin/main` `8ff09e7` / PR `#175`),
[checkpoint](checkpoints/2026-12-10-bounded-roi-drift-screening.md) strip-bounds
`_screen_roi` (`fidelis/postprocess/roi_protection.py`,
`_ROI_SCREEN_STRIP_THRESHOLD = 1_000_000`) via `_roi_diffs_and_locks`,
`_roi_coherence_strips`, `_roi_ref_mean_and_var` (rejecting flat ROIs before
enumerating candidate shifts), and `_roi_patch_shift_strips`
(`tests/test_bounded_composition_drift.py`; `16.78 MP` full-frame `hardware` ROI
`measure_fabric_hardware_faithfulness` peak memory footprint `293.2 MiB` vs `1,258.2 MiB`
on `8ff09e7`, `-76.7%`, `0` swaps). `MEL-66` (`F13`) remains `In Progress`; external
`E2..E4` gates stay unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60`
corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance,
`F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13`
30-case blind ballots, `F16` dual-owner release signoff).

## ROI-only F4 drift screening & single-case audition metric deduplication · 2026-12-10

On `work/f13-f4-roi-drift-fastpath` (merged PR `#175` `8ff09e7`),
[checkpoint](checkpoints/2026-12-10-f4-roi-drift-and-audition-dedup.md) adds
`include_block_screening: bool = True` to `screen_internal_drift`
(`fidelis/postprocess/roi_protection.py`), passes `include_drift_guard_mask=False,
include_block_screening=False` from `_hardware_drift` (`fidelis/eval/material_metrics.py`),
and reuses `detail_metrics` in `measure_pipeline_metrics` (`fidelis/eval/pipeline_metrics.py`)
during `_run_single_case_audition` (`fidelis/studio/audition.py`) (`16.78 MP` F4 hardware-ROI
probe `0.48 s` vs `15.29 s`, `31.9x` speedup; `23.04 MP` single-case audition `55.01 s` vs
`73.89 s`, `-25.6%`; `717` unittest `OK (skipped=1)`, `149/149` pytest, all 12 shell suites,
Node/diff checks). `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay
unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots,
`F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid
Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind
ballots, `F16` dual-owner release signoff).

## Strip-bounded F4 hardware overshoot & locked-mismatch evaluation · 2026-12-10

On `work/f13-bounded-material-hardware-metrics` (based on `origin/main` `97068c7` / PR `#172`),
[checkpoint](checkpoints/2026-12-10-bounded-material-hardware-metrics.md) replaces full-ROI
`_bt709_luminance` / `cv2.dilate` / `cv2.erode` / `float64` overshoot allocations in
`_hardware_report` (`fidelis/eval/material_metrics.py`) with 256-row strip-padded
`_hardware_roi_overshoot` and moves `protected` `float32` conversion in
`_locked_mismatches_without_rois` inside the `_STRIP_ROWS` loop (`tests/test_bounded_composition_drift.py`;
`16.78 MP` peak memory footprint `217.7 MiB` vs `655.8 MiB`, `-66.8%`, `0` swaps).
`MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay unchanged (`#134`
split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI
GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators, `F08`/`F15`
physical mobile touch QA, `F13` 30-case blind ballots, `F16` dual-owner release signoff).

## Single-pass F3 contour excursion zero-plateau shortcut & active-row bounding · 2026-12-10

On `work/f13-contour-excursion-fastpath` (based on `origin/main` `3ff81e2` / PR `#171`),
[checkpoint](checkpoints/2026-12-10-f3-contour-excursion-fastpath.md) adds a single-pass
`zero_count` / `min_pos` shortcut in `_contour_excursion`, active-row `[r0, r1)` bounding
in `_excursion_strips`, and empty-strip skipping in `_dilate_contour_strips`
(`fidelis/eval/texture_metrics.py`, `tests/test_detail_metrics.py`), avoiding 7+ redundant
`cv2.dilate`/`cv2.erode` full-image scans when `contour_count > _MAX_PERCENTILE_SAMPLES`
(`16.78 MP` probe `0.105 s` vs `0.261 s`, `2.49x` speedup, exact tuple equality; `713`
unittest `OK (skipped=1)`, `149/149` pytest, all 7 shell suites, Node/diff checks). `MEL-66`
(`F13`) remains `In Progress`; external `E2..E4` gates stay unchanged (`#134` split/slot
reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU
worker & commercial license clearance, `F12` paid Clarity/Krea comparators, `F08`/`F15`
physical mobile touch QA, `F13` 30-case blind ballots, `F16` dual-owner release signoff).

## Zero-copy RGB single-case audition & sequential F3 luminance lifetimes · 2026-12-08

On `work/f13-rgb-audition-charmeuse` (based on `origin/main` `9fadda8` / PR `#170`),
[checkpoint](checkpoints/2026-12-08-rgb-audition-and-f3-lifetime.md) passes
`input_color_order="rgb"` without `[:, :, ::-1]` copies in `_run_single_case_audition`
(`fidelis/studio/audition.py`, carried forward from closed PR `#169`) and sequences
`y_bic` / `y_cand` lifetimes in `measure_oversharpening_restraint`
(`fidelis/eval/texture_metrics.py`) so at most two `_float32_plane` buffers coexist during
`hp` / FFT stages (`712/712` unittest, `149/149` pytest, all 7 shell suites, Node/diff
checks; `100 MP` F2+F3 peak memory footprint `221.7 MiB`, `-85.3%` vs `7aa8d0c`, `0` swaps;
`23.04 MP` single-case audition `1,005.9 MiB`, `0` swaps). `MEL-66` (`F13`) remains
`In Progress`; external `E2..E4` gates stay unchanged (`#134` split/slot reconciliation,
`mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial
license clearance, `F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch
QA, `F13` 30-case blind ballots, `F16` dual-owner release signoff).

## Bounded `texture_metrics` bool planes, streaming percentiles & large-ROI `material_metrics` · 2026-12-08

On `work/f13-bounded-texture-bools-20261208` (based on `origin/main` `1eb2e23` / PR `#168`),
[checkpoint](checkpoints/2026-12-08-bounded-texture-bools-percentiles.md) records `_bool_plane`
memmap backing above `16_000_000` px, strip-wise pool/ROI mask evaluation (removing full-frame
`pool_mask`, `roi_mask`, and `contour_core` allocations), and `_bounded_strip_percentiles`
(`_MAX_PERCENTILE_SAMPLES = 1_000_000` histogram narrowing + plateau resolution) in
`fidelis/eval/texture_metrics.py`, plus `_float32_plane` / `_fill_zero_mean` bounding for
large fabric ROIs in `fidelis/eval/material_metrics.py` (`711/711` unittest, `149/149`
pytest, all 7 shell suites, Node/diff checks; `23.04 MP` `measure_scale_matched_metrics(...)`
peak memory footprint reduced from `732.0 MiB` on `7aa8d0c`/`1eb2e23` to `548.1 MiB`,
`-25.1%`, `0` swaps). `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay
unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots,
`F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid
Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind
ballots, `F16` dual-owner release signoff).

## Memmap-backed `RestorationRunner`, `MultiDiffusionTiler`, `compose_regions` & `audition.py` · 2026-12-08

On `work/f13-memmap-runner-audition` (based on `origin/main` `7aa8d0c` / PR `#167`),
[checkpoint](checkpoints/2026-12-08-memmap-runner-audition.md) records `TemporaryFile`-backed
`np.memmap` array allocation (`alloc_array_buffer` / `copy_array_strips` in
`fidelis/postprocess/regions.py`) above `16_000_000` px across `compose_regions`,
`MultiDiffusionTiler.process` (`fidelis/engine/tiler.py`), padded-strip `_bicubic_upscale` +
`keep_base_4x` (`fidelis/engine/restoration_runner.py`), strip-streamed `.npy` checkpoint
writes (`fidelis/engine/checkpoints.py`), and `result.base_4x` reuse in
`fidelis/studio/audition.py` (`710/710` unittest, `149/149` pytest, all 7 shell suites,
Node/diff checks; `23.04 MP` `RestorationRunner.run()` peak memory footprint `376.7 MiB`,
and `run_model_vs_bicubic_audition` reduced from `1,313.1 MiB` on `085e2b5` to `957.3 MiB`,
`-27.1%`). `MEL-66` (`F13`) stays `In Progress`; external `E2..E4` gates stay unchanged
(`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07`
SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators,
`F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots, `F16` dual-owner release
signoff).

## `195.1 MP` `mac_keyhole_buttonhole` `RealeSR-general-v3` (`blend0.35`) diagnostic & `backlog.json` reconciliation · 2026-12-08

On `work/f13-macro-keyhole-20261208` (based on clean `origin/main` `085e2b5` / PR `#166`),
[checkpoint](checkpoints/2026-12-08-macro-keyhole-blend035.md) records the completed `$0`-cost
`RealeSR-general-v3` (`detail_blend_weight: 0.35`) diagnostic on non-conflicted `CC0-1.0`
macro case `mac_keyhole_buttonhole` (`3024×4032 → 12096×16128`, `195.1 MP`,
`871.86 s` real, `2.32 GiB` max RSS, `3.72 GiB` peak memory footprint, `0` swaps):
`PASS_MATERIAL_DETAIL` (`drift: PASS`, `190,512` blocks, `0` flagged, `0.0 px` max shift,
`0` locked mismatches on `purl_stitch`, CRC-verified PNGs, guarded output bitwise equal to
`bicubic_4x.png` while raw `.npy` checkpoints stay preserved separately;
`acceptance_summary.json` remains `overall_status: "failed"`), plus
`docs/project/backlog.json` reconciliation to `085e2b5` (PR `#166`). Remaining on-disk
non-conflicted calibration source `tex_charmeuse_satin` (`646.5 MP`, `satin_sheen`
`texture_allowed` ROI) stays deferred on this `8 GB` RAM host (`RestorationRunner` +
`audition.py` concurrent `1.81 GiB` arrays + `9.64 GiB` tiler memmaps); external `E2..E4`
gates stay unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots,
`F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid
Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind
ballots, `F16` dual-owner release signoff).

## `163.8 MP` `mac_debossed_leather_stamp` `RealeSR-general-v3` (`blend0.35`) diagnostic & `backlog.json` reconciliation · 2026-12-01

On `work/f13-macro-debossed-20261201` (based on clean `origin/main` `47c81fb` / PR `#164`),
[checkpoint](checkpoints/2026-12-01-macro-debossed-blend035.md) records the completed `$0`-cost
`RealeSR-general-v3` (`detail_blend_weight: 0.35`) diagnostic on non-conflicted Public-Domain
macro case `mac_debossed_leather_stamp` (`3917×2614 → 15668×10456`, `163.8 MP`,
`474.60 s` real, `2.29 GiB` max RSS, `4.05 GiB` peak memory footprint, `0` swaps):
`PASS_MATERIAL_DETAIL` (`drift: PASS`, `160,230` blocks, `0` flagged, `0.0 px` max shift,
`0` locked mismatches, CRC-verified PNGs, guarded output bitwise equal to `bicubic_4x.png`
while raw `.npy` checkpoints stay preserved separately; `acceptance_summary.json` remains
`overall_status: "failed"`), plus `docs/project/backlog.json` reconciliation to `47c81fb`
(PR `#164`/`#165`). Remaining on-disk calibration sources (`mac_keyhole_buttonhole` `195.1 MP`,
`tex_charmeuse_satin` `646.5 MP`) are gated on freeing `/` disk headroom (`1.6 GiB` free
after this run); external `E2..E4` gates stay unchanged (`#134` split/slot reconciliation,
`mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial
license clearance, `F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA,
`F13` 30-case blind ballots, `F16` dual-owner release signoff).

## Strip-streaming `RestorationRunner`, `compose_regions` & plateau-safe ROI protection · 2026-12-01

On `work/f13-bounded-runner-roi-20261201` (PR `#164`, rebased onto `origin/main` `b84bbed` / PR `#165`),
[checkpoint](checkpoints/2026-12-01-strip-streaming-runner-roi.md) records 256-row `compose_regions_streaming` / `strip_masks_fn`
(`fidelis/postprocess/regions.py`), strip-based `build_roi_guard_receipt` + plateau-safe `_bounded_sobel_percentile_95`
(fixing Codex P2 under `_MAX_PERCENTILE_SAMPLES = 1_000_000`) + absent-optional-mask `_validate_optional_mask` preservation
(fixing Codex P2 on zero-plane allocations) + `lock_from_rois` strip drift screening
(`fidelis/postprocess/roi_protection.py`), and on-demand strip texture-guard composition in `fidelis/engine/restoration_runner.py`
(`705/705` unittest, `149/149` pytest, all 7 shell suites, Node/diff checks; `23.04 MP` `RestorationRunner.run()` peak memory
footprint reduced from `1027.1 MiB` on `fc0009e` to `501.9 MiB` (`-51.1%`), and single-case `run_model_vs_bicubic_audition`
reduced from `1.08 GiB` to `776.4 MiB` (`-29.9%`)). `MEL-66` (`F13`) stays `In Progress`; remaining external `E2..E4` gates stay
unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker &
commercial license clearance, `F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind
ballots, `F16` dual-owner release signoff).

## Macro `RealeSR-general-v3` (`blend0.35`) batch1 checkpoint & CLI gate hardening · 2026-12-01 (merged PR `#165` `b84bbed`)

On `work/f13-macros-batch1-20261201` (merged PR `#165` at `b84bbed`, based on `origin/main` `fc0009e`),
[checkpoint](checkpoints/2026-12-01-macros-blend035-batch1.md) records the completed `$0`-cost
`RealeSR-general-v3` (`detail_blend_weight: 0.35`) macro calibration diagnostic on
`mac_woven_neck_label` (`103.5 MP`) and `mac_twin_needle_topstitch` (`116.2 MP`): both
passed `PASS_MATERIAL_DETAIL` (`0` locked mismatches, `0.0 px` shift, CRC-verified PNGs,
guarded outputs bitwise equal to `bicubic_4x.png` while raw `.npy` checkpoints stay
preserved separately; `acceptance_summary.json` remains `overall_status: "failed"`).
Also hardened `_automated_gate_flags` in `scripts/audition-melato.py` (`tests/test_audition_receipt.py`)
so `detail_metrics: None` fails closed cleanly instead of raising `AttributeError`.
Remaining external `E2..E4` gates stay unchanged (`#134` split/slot reconciliation,
`mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial
license clearance, `F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch
QA, `F13` 30-case blind ballots, `F16` dual-owner release signoff).

## Bounded `RestorationRunner`, ROI protection & audition memory · 2026-12-01 (merged PR `#163` `fc0009e`)

On `work/f13-bounded-runner-roi-memory` (merged PR `#163` at `fc0009e`, based on `origin/main` post-PR `#162`),
[checkpoint](checkpoints/2026-12-01-bounded-runner-roi-memory.md) records `return_alpha=False` in
`fidelis/postprocess/regions.py`, in-place strip-wise ROI/Sobel mask construction and optional
`include_masks` / `include_drift_guard_mask` flags in `fidelis/postprocess/roi_protection.py`,
preserve-only fast-path + bounded mask lifetimes in `fidelis/engine/restoration_runner.py`, and
early `result.raw_candidate` release after raw oversharpening screening in
`fidelis/studio/audition.py` (`700/700` unittest, `149/149` pytest, all shell/Node/diff checks;
`23.04 MP` peak memory footprint reduced from `1.95 GiB` to `1.55 GiB` with `texture_allowed` +
`preserve` ROIs and `821.3 MiB` for preserve-only ROIs). `MEL-66` (`F13`) stays `In Progress`;
remaining external `E2..E4` gates stay unchanged (`#134` split/slot reconciliation, `mel_032` +
`14/60` corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance,
`F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind
ballots, `F16` dual-owner release signoff).

## Audition crop-link percent-encoding & `main` (`4aa8881`, PR #161) reconciliation · 2026-12-01 (PR #162 `0cfa258`)

On `work/f13-crop-href-reconcile-20261201` (merged PR `#162`, rebased onto `origin/main` `4aa8881`
after PR `#161` merged), fixed PR #159's unresolved P2 finding in `fidelis/studio/audition.py`
(`_format_crop_href` percent-encodes relative crop links via `urllib.parse.quote(..., safe="/")`)
with regression coverage in `tests/test_model_audition.py`, and reconciled `STATUS.md`,
`HANDOFF.md`, and `backlog.json` to `4aa8881` (PR #161). Remaining external `E2..E4` gates stay
unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07`
SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators,
`F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots, `F16` dual-owner release signoff).

## Audition streaming PNGs, deferred `bicubic_rgb` & PR #159/#160 landing · 2026-12-01

On `work/resume-20261201` (merged to `main` at `4aa8881`, PR #161, based on `e8e4308` after
PR #159 `e86641c` and PR #160 `e8e4308`), [checkpoint](checkpoints/2026-12-01-audition-streaming-png-and-pr159-160.md)
records Codacy remediation + merge for PR #159 (streaming zoomed crops & bounded HTML
report size), rebase + merge for PR #160 (bounded strip/memmap `F2`/`F3` `texture_metrics`),
and streaming full-frame PNG export (`_write_rgb_png_file` via `write_rgb_png`) +
deferred `bicubic_rgb` allocation in `fidelis/studio/audition.py` (`698/698` unittest,
`149/149` pytest, all shell/JS/diff checks, `23.04 MP` end-to-end probe `~775.8 MiB` max RSS).
`MEL-66` (`F13`) stays `In Progress`; remaining external `E2..E4` gates stay unchanged
(`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07`
SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea
comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots,
`F16` dual-owner release signoff).

## 198.7 MP twill `RealeSR-general-v3` (`blend0.35`) & bounded tiling · 2026-12-01

On `work/resume-20261201` (`ce11c96`, based on `main` `23ca4e0`), [checkpoint](checkpoints/2026-12-01-twill-198mp-realesr-blend035.md)
records bounded row-mapped `np.memmap` tiling (`fidelis/engine/tiler.py`) + 256-row strip
`detail_blend_weight` blending (`fidelis/studio/hybrid_texture.py`) and a `$0`-cost
`tex_cotton_twill_chino` (`4351×2854 → 17404×11416`, `198.7 MP`, `diagonal_wale` ROI)
`RealeSR-general-v3` (`detail_blend_weight: 0.35`) diagnostic (`1833.92 s`,
`2,321,268,736` bytes / ~2.16 GiB peak RSS, `0` swaps). Automated outcome is
**`PASS_MATERIAL_DETAIL`** (`drift: PASS`, `194,208` blocks, `0` flagged, `0` locked
mismatches; `F2` var `1.022967`, `F3` overshoot frac `0.012022`, `F4` weave orient
`0.992923`), while `acceptance_summary.json` stays `overall_status: "failed"`
(`unfrozen_diagnostic_no_human_review`, `ballots: []`). Remaining external `E2..E4` gates
stay unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots,
`F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid
Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case blind
ballots, `F16` dual-owner release signoff).

## Multi-case `RealeSR-general-v3` (`blend0.35`) calibration · 2026-12-01

On clean `main` `df681e1`, [checkpoint](checkpoints/2026-12-01-boucle-tweed-and-zip-blend035.md)
records a zero-cost two-case `RealeSR-general-v3` (`detail_blend_weight: 0.35`) calibration
diagnostic (`135.60 s`, `1,469,677,568` bytes peak RSS, `0` swaps). `tex_boucle_tweed`
(`3580×2708`, `tweed_dye` texture ROI) passed all F2/F3/F4 and drift gates
(`PASS_MATERIAL_DETAIL`, `F2` var `1.130037`, `F3` overshoot frac `0.022333`, `F4` weave
orient `0.988365`). `mac_two_way_brass_zip` (`4264×6400`, `zip_teeth` `must_lock_base: true`,
no `texture_allowed` ROI) passed guarded `PASS_MATERIAL_DETAIL` with `candidate_4x.png`
bitwise equal to `bicubic_4x.png` (`0` locked mismatches, proving fail-closed unknown/locked
preservation while `raw_candidate.npy` stays preserved separately). `acceptance_summary.json`
remains `overall_status: "failed"` (`unfrozen_diagnostic_no_human_review`). Remaining
external `E2..E4` gates stay unchanged (`#134` split/slot reconciliation, `mel_032` + `14/60`
corpus slots, `F05`/`F06`/`F07` SDXL ComfyUI GPU worker & commercial license clearance,
`F12` paid Clarity/Krea comparators, `F08`/`F15` physical mobile touch QA, `F13` 30-case
blind ballots, `F16` dual-owner release signoff).

## Cashmere blend 0.35 checkpoint replay · 2026-12-01 · #155

On clean `main` `f23d8b7`, [checkpoint](checkpoints/2026-12-01-cashmere-blend035-replay.md)
records hash verification and `--replay-checkpoint-dir` completion (`inference_executed: false`,
`25.01 s`, `894,484,480` bytes peak RSS) for `tex_cashmere_cable_knit` (`RealeSR-general-v3`,
`detail_blend_weight: 0.35`). Outcome is `PASS_MATERIAL_DETAIL` (replayed `2700×3600` PNGs
pixel-identical to interrupted PNGs, `max_abs_diff: 0`), while `acceptance_summary.json`
stays `overall_status: "failed"` (`unfrozen_diagnostic_no_human_review`). Original failed
`blend1.0` run and interrupted raw checkpoint directory stay untouched. Remaining external
`E2..E4` gates (`#134` split/slot reconciliation, `mel_032` + `14/60` corpus slots, `F05`/`F06`/`F07`
SDXL ComfyUI GPU worker & commercial license clearance, `F12` paid Clarity/Krea comparators,
`F08`/`F15` physical mobile touch QA, `F13` 30-case blind ballots, `F16` dual-owner release
signoff) remain open.

## Cashmere rejection and smaller local texture feasibility · 2026-11-28

[Checkpoint](checkpoints/2026-11-28-cashmere-and-local-texture.md) records actual
cleared RealeSR inference on the newly filled cashmere calibration case at native
2700×3600: 38.214 s, separate baseline/candidate/raw checkpoints and randomized
calibration review files. Existing gates reject halo/ringing and geometric drift;
no human review or release acceptance is claimed. Smaller diffusion alternatives
were researched and an isolated environment prepared, but available local RAM/disk
stopped that experiment before weights/inference. Next: conservative calibration
recipe investigation under unchanged gates, retaining this failed result.

## Clean native preview bootstrap · 2026-11-28 · #149

The [native checkpoint](checkpoints/2026-11-28-native-preview-bootstrap.md) records
new-archive Python installation and fresh native-home bootstrap from pinned runtime
archives and freshly downloaded, verified RealeSR weights. Actual M1 preset →
regions → export again preserves all 588,000 protected pixels and reproduces the
established export hash. Owner runtime untouched; no DF2K installed. Runtime/model
notices are pinned and confined, including the independently found model-notice
symlink gap. Existing Python/OS and input preparation remain prerequisites; quality,
source/corpus, human/device and final approval gates stay open.

## Repeatable offline Python step · 2026-11-28 · #147

The [installer checkpoint](checkpoints/2026-11-28-offline-python-install.md)
records a real new-archive install using 22 hash-locked local wheels, no index/cache
or dependency resolver downloads, local dependency/import checks and retained
failure receipts. The resulting M1 environment completed actual NCNN preset →
regions → export, again preserving all 588,000 protected pixels. Existing Python
and isolated NCNN runtime were prerequisites; native bootstrap/redistribution,
quality/device/human and final approval gates remain open.

## Current archive and real protected export · 2026-11-27 · #145

The [current workflow checkpoint](checkpoints/2026-11-27-current-archive-workflow.md)
verifies committed `8d621e2` from audited source archives in a fresh Python
environment: actual Fast_Fidelity/RealeSR NCNN inference, regional reblend and
1324×1976 export; all 588,000 protected pixels match exactly. Export SHA matches
the historical workflow. Free dependency downloads and pre-existing NCNN runtime
were required; this is not disconnected install or human/device/quality approval.
The superseded local raw-checkpoint WIP is preserved at `ce950d6`, not merged.

## 198.7 MP twill raw-checkpointed evaluation · 2026-11-27 · #129 & #135

On clean `main` `b414a90` (`PR #142`), [twill checkpoint](checkpoints/2026-11-27-twill-198mp-raw-checkpoint-eval.md)
records full `17404×11416` (`198,684,064` px) `tex_cotton_twill_chino` raw-checkpointed
SwinIR MPS inference (`345` tiles, `raw_candidate.npy` / `bicubic_base.npy` `596,052,320`
bytes each) followed by `--replay-checkpoint-dir` bounded evaluation (`1195.33 s` wall
time, `2.58 GiB` peak RSS, `PASS_MATERIAL_DETAIL`, PR #133 `F4` `weave_energy_ratio: 1.015712`,
and `inspect_cached_generated_png` CRC/IEND verification with Pillow `DecompressionBombError`
preserved). This is an unfrozen single-case calibration diagnostic (`overall_status: "failed"`
in `acceptance_summary.json`), closing the `#129` and `#135` execution scope while `#134`
owner manifest/slot reconciliation, `F06` SDXL GPU worker, `F12` remaining `14/60` slots &
paid Clarity/Krea comparators, `F13` 30-case blind ballots, `F08`/`F15` physical mobile touch
QA, and `F16` dual-owner signoff remain open.

## Historical source-evidence & corpus-slot resolution plan · 2026-11-26 · #134

Against `main` `7336376` (`#141`), [source-evidence plan](checkpoints/2026-11-26-source-evidence-plan.md)
documents the exact `12` cross-split source-SHA conflicts (`113` unique hashes,
`14` missing slots, `0` schema errors), disqualifies `por_held_high_iso_backstage` /
`mel_014` (`bd1249a6...`) as untouched held-out certification for compared models,
qualifies `por_held_glasses_reflection` / `mel_056` (`6a466d2f...`) as repeated
held-out diagnostic evidence, records the missing off-repo `por_deep_skin_studio`
master (`mel_032`), and records the `2026-11-26` CC0/PD audit confirming the `14`
missing slots remain unfilled without relaxing criteria. Remaining gates are
strictly external/owner (`#134` owner manifest/slot reconciliation, `#129`/`#135`
198.7 MP twill evaluation on sufficient disk/torch host, `F06` SDXL GPU worker,
`F12` remaining `14/60` slots & paid Clarity/Krea comparators, `F13` 30-case blind
ballots, `F08`/`F15` physical mobile touch QA, and `F16` dual-owner signoff).

## Cashmere cable-knit CC0 corpus fill · 2026-11-26 · F12 / MEL-63

Frozen 60-case readiness is now **46/60** (`calibration 25/30`, `held_out 21/30`;
`textiles 10/12`, `14` missing slots retained) after populating
`tex_cashmere_cable_knit` with a visually inspected (full-frame and 1:1 ROI
crop), SHA-256-verified CC0-1.0 FIDM Museum photograph via Wikimedia Commons
(`File:2015_Rick_Owens_man%27s_jumpsuit,_Sphinx_collection,_cashmere_knit_04.jpg`,
off-repo `cc0_wikimedia_rick_owens_cashmere_knit_04.jpg`, `675×900` sRGB 8-bit,
SHA-256 `6af1b25db499aad3dc1271805ad2098a6f26175f9dd8eb4e054a0fc33b43c2fc`,
`yarn_twist` `bbox_norm [0.15, 0.15, 0.85, 0.85]`). Source-SHA split preflight
is unchanged except for adding this unique calibration hash (`113` unique hashes,
same `12` pre-existing conflicts and `14` unknown hashes). Remaining `14`
missing slots (`6` requiring model releases, `8` specialty materials/hardware/cutouts)
stay unfilled without weakening fiber, construction, or release criteria.

## Source-hash split preflight · 2026-11-25 · #134

The [preflight checkpoint](checkpoints/2026-11-25-source-split-preflight.md) adds a
read-only explicit-manifest CLI. Actual current inventories block: 12 cross-split
source-SHA conflicts and 15 unknown hashes. No splits/criteria were changed.
Run before qualification; this does not automatically intercept audition runs or
prove untouched historical exposure. Resolve the source-evidence plan before F13.

## Native execution and evidence integrity · 2026-11-25

#133 merged at `5099a7a`; [execution checkpoint](checkpoints/2026-11-25-native-execution-evidence.md)
records the actual 198.7MP M1 output hashes, interrupted evaluation and corrected
reason for stopping. No quality verdict exists. Exact approved assets recovered
are now nine (new synthetic mel096; no added GT coverage). Drive image pagination
is complete. Source-hash audit found actual calibration exposure for one frozen
held-out source; #134 tracks isolation, #135 raw checkpoints/cached-artifact reading.
Continue these software/evidence tasks independently; final approval remains open.

## Weave acceptance precision · 2026-11-25 · #129

The [precision checkpoint](checkpoints/2026-11-25-weave-precision.md) records a
correction to #131's float64 strip reduction. Disk-backed shifted C-order power
and the reference NumPy/BLAS scalar calculations preserve the existing weave
criterion. A 2048×3072 M1 probe matches both reference outputs exactly, with peak
RSS 258,736,128 bytes versus the original 637,206,528; extra disk passes cost time.
This is numerical/resource evidence only. The full 198.7MP twill run and release
quality/human/device/owner gates remain open.

## Native-grid evaluation memory · 2026-11-25 · #129

The [memory checkpoint](checkpoints/2026-11-25-evaluation-memory.md) records a
disk-backed full-grid spectral path, bit-identical chunked luminance and reduced
F2/F3 temporary arrays. Actual M1 operation probes reduced spectral peak RSS
from 484,360,192 to 129,286,144 bytes at 2048×3072. Retained guarded zipper
pixels were evaluated at 4264×6400 in 7.127 s / 1,516,470,272 bytes peak RSS;
this is a resource probe of identical protected pixels, not a new model pass.
Original raw model failures remain. #129 is partial: bound remaining material,
drift and composition buffers before retrying the full 198.7MP twill target.

## Diagnostic receipt correction · 2026-11-25 · #127

`scripts/audition-melato.py --evaluate-acceptance` now saves
`audition_receipt.json` with actual protocol/manifest hashes, available checkpoint
hash, Python version and code identity. A dirty checkout or source archive without
Git cannot claim an exact commit. Diagnostic manifests are not corpus locks, and
this command cannot claim a frozen calibration recipe. Older summaries containing
`audition-melato-local`, `unfrozen-melato-audition`, `melato-protocol-v1` or weight
hash `local` contain placeholders; their `receipt.complete: true` is invalid.
Retain their image/metric evidence, but regenerate receipt/acceptance metadata
before using them for release qualification. No quantitative criterion changed.

## Specialty material eligibility audit & corpus fills · 2026-11-25

Treat **45/60** fixed slots as available (`calibration 24/30`, `held_out 21/30`)
after the material eligibility and construction-fit audits (#122 `46/60` ->
`43/60`, #123 `43/60` -> `41/60`), PR #124 (`tex_held_jacquard_brocade`,
`CH 18766647-30`, Public-Domain Cooper Hewitt tonal floral silk jacquard,
`3774×4096`), PR #125 (`tex_cotton_twill_chino`, Wikimedia Commons
`Chino_pants_close-up_-_DSC02850.JPG`, `CC0-1.0`, `4351×2854`), and verification
of `tex_charmeuse_satin` (Rijksmuseum `BK-1978-283-A`, Public domain, `5588×7231`,
cream/ivory silk charmeuse bias-cut drape) and `tex_boucle_tweed` (Wikimedia
Commons `File:Boucle_fabric.jpg`, `PD-self`, `895×677`, multicolour woven bouclé
tweed macro). All five separated candidate review records remain preserved in
`experiments/corpus_material_candidate_reviews.json`; the remaining `15` unfilled
slots stay missing until exact-subject/model-released sources are verified. Do not
weaken fiber, construction, colour or split requirements to fill a slot.

## Active v1 evidence recovery · 2026-11-24

Execution remains authorized; creative and production approval remain pending.
The package manifest identifies `86c4f86d` with `merged_to_main: true`, retaining
the redistribution-cleared archives from #115/#116. Newer engineering work
includes #128 (`83f739a`) and the memory checkpoint above; these archives do not
include newer code. Rebuild against the eventual frozen release candidate and
verify its hashes, rather than labelling historical packages current.
The approved 97 Melato masters have an existing rights receipt in
`docs/CORPUS_ACQUISITION_PROPOSAL.md`; recover exact bytes by manifest hashes
from connected Drive rather than requesting renewed rights approval. Local
inventory currently has 34 unique images and eight inventory SHA matches.
The remaining specialty slots require material/ROI suitability review.

Official ComfyUI was exercised in isolated temporary environments; recorded M1
MPS inference/preflight and async receipts remain historical device evidence.
The temporary environments were subsequently lost. On 2026-11-25 the local
8188/8189 probes both failed to connect; this is current worker health, not a
retraction of earlier inference. Torch/Spandrel and pinned local weights are
available in the durable release-agent checkout. Restore a local worker from
the recorded tooling when needed; worker setup is independent engineering work,
not an owner-access requirement.

Current signoff policy permits the same person to fill creative-owner and
release-owner roles; neither final approval has been supplied. Independent F13
blind reviewers remain separately required. Existing M1 latency/RSS, composition,
and rollback evidence remains reusable within its recorded model/device scope.

Use this page when another human or AI takes over without the conversation.

## Mission

Natural fashion/product restoration with exact region protection and believable
photographic detail. Target: controlled Clarity-style generation plus the requested
Krea-style editable region workflow. Competitive parity is not established.

## Locate the actual work

- Repository: https://github.com/TheHighBrid/Fidelis
- Current Studio code: integrated into `main` through [PR #82](https://github.com/TheHighBrid/Fidelis/pull/82), merge `7310aa6` (2026-11-20). Latest inspected `main` is `127385d` (2026-11-23 19:58 ET, PR #98). Check newer commits before working.
- Audited baseline `0f10ca6` and PR #12 are historical references, not the current checkout. PR #12 is merged via #82; it is not pending. No release or quality acceptance is implied.
- Execution board: https://linear.app/melato/project/fidelis-studio-a057f366fa71
- Umbrella: GitHub #11 / Linear MEL-53. Stable plan IDs: F01-F17.

## Read and act

1. `AGENTS.md`, `ONBOARDING.md`, `STATUS.md` and `RISKS.md` in this documentation set.
2. Check `git status`, current branch, latest PR and relevant Linear dependencies.
3. Claim one bounded deliverable; record owner, files/interfaces and acceptance.
4. Reuse contracts and tests. Do not restart a framework/model-selection project.
5. Return a checkpoint receipt with SHA, actual results, limits and next action.

## Achieved and remaining

F01-F04 implementation exists: plan, compositor/CLI, persisted artifacts and budgets.
F05-F08 are partial: capability inventory, local Comfy transport/CLI, run identity,
mask painting/erase/undo and review. The local snapshot had 62 Python tests passing,
plus web UI integration/smoke/JS checks. That is fixture/protocol evidence.

Missing: actual selected weights and live worker output, live queue/cancellation
qualification, visual/device acceptance, automatic segmentation,
structural detection, managed colour/alpha/precision export, full corpus/comparator
quality acceptance, robust batches and release packaging/signoff.

Audited executor: no PyTorch, native candidate/runtime, NVIDIA tooling, reachable
ComfyUI worker or configured cloud keys. This does not describe the owner's device.
Do not ask the owner to retry known failed model experiments. Finish independent
engineering/evidence preparation and record precise unavailable access if needed.

## Do not regress

Unknown regions stay base; explicit protection wins. No silent resizing to align
outputs, no silent remote upload/retry, no invented model/LoRA, no default grain or
beauty smoothing, no fake LPIPS/C2PA/performance/quality claim. Retain the rejected
Nomos and source-fusion history. One full-resolution output per file.

## Current review work

Read the risk register for the legacy large-input import, provenance, metric-label
and network-bind findings. The fixture-tested implementations from PR #12 are on
`main` via #82; that is not a release. See the latest receipts below. The
[backlog snapshot](backlog.json) maps actual Linear links.

## Latest pipeline integrity delivery

D01-D04 are implemented and fixture-tested; this 2026-11-10 receipt predates the #82 merge of PR #12. The latest full Python run passed **77 tests**. See the
[2026-11-10 integrity receipt](checkpoints/2026-11-10-pipeline-integrity.md)
for changes, compatibility requirements, verification and remaining live gates.
Next independent work: F07-A asynchronous execution and F08-A native crop inspection.

## Background generation delivery · 2026-11-10

F07-A adds the opt-in durable queue, editor generation/status controls, scoped local
cancellation and explicit same-run recovery. **92 Python tests pass**; fixtures do
not certify live model quality. This 2026-11-10 receipt predates the #82 merge of PR #12. See the
[async checkpoint](checkpoints/2026-11-10-async-generation.md) for evidence, resource limits and recovery boundaries.
Next implementation: F08-A native-pixel inspection. Live worker, device acceptance
and aggregate generated-cache retention remain open.

## Native inspection delivery · 2026-11-10

F08-A adds read-only, same-grid native crops with 100/200% CSS-pixel comparison,
revision pinning and stale-load protection. **102 Python tests pass**, including
Node geometry/DOM contracts; real browser/touch visual acceptance is separate.
This 2026-11-10 receipt predates the #82 merge of PR #12. See the [native inspection receipt](checkpoints/2026-11-10-native-inspection.md).
Next: F08-B browser/device acceptance and F12-A corpus/ROI preparation. Live model
quality, confidence masks and resource/release gates remain open.

## Corpus inventory delivery · 2026-11-10

F12-A now has versioned protocol/slot design, rights/hash/group/ROI inventory and
local audit/freeze/verify tooling. **114 Python tests pass.** Actual audit: eight
regression assets, zero production-eligible cases and 60 unfilled slots. F12-A
remains In Progress; the production corpus is not frozen. See the
[corpus checkpoint](checkpoints/2026-11-10-corpus-inventory.md). Next: real corpus/permission/ROI review before tuning;
confidence-mask interfaces and browser/device review can proceed independently.

## Mask suggestion interface · 2026-11-10

F09 adds source-bound imported probabilities, confidence/ambiguity gating, persisted
preview and explicit accept/discard. Acceptance fills only untouched areas and
preserves manual masks/protection. **125 Python tests pass.** F09 remains partial;
no automatic segmentation model is configured or quality-qualified. See the
[mask suggestion checkpoint](checkpoints/2026-11-10-mask-suggestions.md). Next: actual model/label/terms and ROI
qualification, with browser/device and production corpus gates still open.

## Local SegFormer B0 audition · 2026-11-10

F09 now has a pinned optional CPU runner and one live photo smoke test.
The candidate proposed texture on patch and zipper ROIs. A manual patch lock
preserved every locked pixel. Commercial rights, wider ROI accuracy and
target-device performance remain open. See the [audition](../SEGFORMER_B0_AUDITION.md).

## Structural ROI locks and screening · 2026-11-12

F10 now supports revision-bound rectangle locks and read-only structural reports.
The CPU photo replay preserved all 6,461 locked patch and zipper pixels exactly.
Every pixel outside the locks matched the prior master. Automatic detail detection
and production-corpus validation remain open. See [structural ROIs](../STRUCTURAL_ROIS.md).

## Master export and batch delivery · 2026-11-13

The [export checkpoint](checkpoints/2026-11-13-export-and-review.md) covers
RGB16/alpha CLI reblending, saved batch export and the PR review fixes.
F11 and F14 remain in progress for browser and live-worker acceptance.

Studio now also offers a 16-bit download from a saved revision. It recomputes
the linear-light blend directly from the stored passes and masks in bounded
stripes. See [master export](../STUDIO_EXPORT.md). Managed browser ingest and
target-device colour acceptance remain open.

## Unified M1–M4 implementation, PR #12 hardening & Apple M1 audition · 2026-11-13

All M1–M4 engineering deliverables (`F05-A`, `F05-B`, `F08-B`, `F10`, `F11`, `F12`, `F13`, `F14`, `F15`, `F16`) are now integrated directly on `feat/region-aware-studio` (PR #12) with **189 passing Python unit tests**, zero-defect Chrome CDP browser acceptance (`tests/test-browser-acceptance.sh`), PR #12 review fixes (`16-bit PNG IHDR` guard, lazy `cv2` import, dimension-aware `run_id`), target-device Apple M1 (8 GB) Vulkan NCNN precision-base audition + 4.2 MP (`2048×2048`) end-to-end Studio pipeline evidence (`docs/APPLE_M1_PRECISION_BASE_AUDITION.md`), target-device Apple M1 (8 GB) SegFormer B0 segmentation latency/RSS evidence (`docs/SEGFORMER_B0_AUDITION.md`), and tracked `v3.1.0` release candidate manifest (`config/release-candidate-v1.json`).

Do **not** re-implement `F05-A`, `F05-B`, `F08-B`, `F10`, `F11`, `F12`, `F13`, `F14`, `F15`, or `F16` from scratch; their modules, CLIs, tests, and docs are already tracked on `feat/region-aware-studio`. Remaining work is strictly external `E2..E4` execution once external assets/workers are provisioned:
1. Live ComfyUI GPU worker preflight & texture workflow qualification (`F05-A`/`F06`/`F07`).
2. Rights-cleared 60-case photographic corpus population (`F12-A`) and live comparator runs (`F12`).
3. Dual-reviewer blind held-out quality signoff (`F13`) and physical Android/iOS touch review (`F08-B`/`F15`).
4. Owner release signoff (`F16`); PR #82 integration is merged, not released.

## Studio review UI polish · 2026-11-19

A scoped branch `work/bot06-studio-ui-krea-polish-20261119` adds display-only mask
channel controls and native-inspector docking/nudging/readout on top of
`feat/region-aware-studio` at `26d80750`. It does not rewrite that branch.
**263 Python tests passed** in 59.962s after installing the missing pytest
importer; web UI, smoke and JavaScript syntax checks passed. Headless Chrome
157.0.8103.50 on Linux exercised a synthetic pair. This is not device or visual
acceptance. See [the receipt](checkpoints/2026-11-19-studio-ui-krea-polish.md).
The same branch now places the canvas and mask legend before the import form at
widths through 780px. The repeated headless Chrome check passed at 390, 900 and
1440px with no horizontal overflow. Do not treat that as F08-B or F15 device signoff.

## Unified Studio & PR stack reconciliation · 2026-11-19

Branch `work/unified-studio-20261119` (stacked on `PR #64` @ `b031001`) unifies
PRs `#48`, `#61`/`#75`, `#65`, `#66`, `#67`, `#69`–`#73`, `#76`–`#81`, passing
**498 Python unit tests**, **140 E2E pytest tests**, Chrome CDP (`0` defects),
deterministic `v3.1.0` packaging, and Apple M1 `E2` zero-cost `RealeSR-general-v3`
qualification. See
[2026-11-19 unified integration checkpoint](checkpoints/2026-11-19-unified-studio-integration.md).

## Coordination refresh · 2026-11-24

Latest inspected `main` is `127385d`. After #82, `main` also has F16 dual-owner
declaration guards (#88–#90), protected-export/structure integrity (#83, #85,
#86, #92), F06 Comfy fail-closed protocol work (#93–#96), docs reconciliation
(#84, #91), and the isolated Context.dev research capture (#98). Fixture CI on
that SHA was green; that is not visual, GPU, device, or release acceptance.

A 2026-11-24 tree/diff audit of leftover open PRs versus `127385d`: #75, #66,
#67, and #81 are fully absorbed and safe to close; #58 and #87 have narrow
unique leftovers (executable mode on `scripts/check-studio-integration.py`, and
#87 also lists three test modules in CI that `main`'s curated workflow omits).
Do not merge dirty or obsolete-based PRs as if their work were missing. See
[STATUS.md](STATUS.md) for the verdict table.

Release gates still open: live ComfyUI GPU worker (E2 / F05-A / F06 / F07),
rights-cleared 60-case corpus (F12; 30/60 slots inventoried but not frozen),
30-case dual-reviewer blind signoff (F13), physical Android/iOS review
(F08-B / F15), owner F16 signoff (the #88–#90 guards are not a signoff),
segmentation/ICC/colour acceptance, and uncertified leftover Codacy findings
on those open PR tips. PR #82 integration is merged, not released.
