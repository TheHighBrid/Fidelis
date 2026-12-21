# Current progress and evidence checkpoint

> #194: clean3bbf792 preview install and real preset/region/export passed.
>588,000 protected and1,548,224 unknown pixels exact; no human quality approval.
> [Current-main evidence](checkpoints/2026-12-21-current-main-fresh-install.md).


> #192: CPU-only Vega attempt reached text/VAE loading but stopped on disk<1GiB.
> No generated output; owned worker stopped. F06 remains open.
> [Receipt and limits](checkpoints/2026-12-21-vega-cpu-feasibility.md).


> #190: experimental pinned Vega worker/VAE execution now evidenced. Denoising
> attempt interrupted by critical-memory guard; no generated texture exists.
> [Actual results and limits](checkpoints/2026-12-21-vega-local-worker.md).

> Latest host inventory:16 exact originals (8 calibration/8 nominal held-out),
>30 declared-available files absent plus14 unfilled slots. Restored portraits retain
>historical exposure limitations. [Evidence](checkpoints/2026-12-21-sixteen-restored-originals.md).

> #186 supersedes the earlier host count:7 local originals verify exactly,
>39 declared-available files remain absent,14 other slots unfilled. Two originals
>recovered; remaining publisher requests rate-limited and deferred.
> [Evidence](checkpoints/2026-12-21-approved-source-recovery.md).

> Current host has5 exact verified corpus originals, not46. The46 figure is
> manifest-declared availability;41 of those files are absent here, and14 other
> slots remain unfilled. Actual freeze readiness remains blocked.
> [Evidence](checkpoints/2026-12-21-freeze-preparation.md).

> #182: mixed real-output composition verifies exact explicit protection and
> unknown-region preservation alongside nonzero allowed fabric contribution.
> [Evidence and limits](checkpoints/2026-12-21-mixed-cashmere-regions.md).

> #180: restored brass-zip native4× inference confirms1,228,032 exact protected
> pixels; whole candidate equals bicubic under its conservative ROI policy.
> This is preservation evidence, not enhancement quality. Overall acceptance
> remains failed. [Checkpoint](checkpoints/2026-12-21-brass-zip-preservation.md).

> #178: full-resolution restored bouclé comparison completed on clean `ec28d84`,
> passing automated calibration gates. Overall acceptance still fails; no human
> review. [Evidence](checkpoints/2026-12-21-boucle-current-main.md).

> #176: exact cashmere CC0 source recovered; current-main `8ca0c6b` actual
> RealeSR blend0.35 native4× diagnostic passes. Overall acceptance remains failed.
> [Evidence and limits](checkpoints/2026-12-21-cashmere-evidence-recovery.md).

> PR #174 precision correction supersedes the historical memory result below:
> floating-point ROI measurement retains the reference reductions; only integer
> diff/lock aggregation remains bounded. The 76.7% memory improvement is withdrawn
> for this revision. Acceptance thresholds remain fixed; boundary regression added.

> **Strip-bounded ROI drift screening (2026-12-10, on `8ff09e7`):**
> On `work/f13-bounded-roi-drift` (rebased onto `origin/main` `8ff09e7` / PR `#175`), strip-bounded `_screen_roi` (`fidelis/postprocess/roi_protection.py`, `_ROI_SCREEN_STRIP_THRESHOLD = 1_000_000`) via `_roi_diffs_and_locks`, `_roi_coherence_strips`, `_roi_ref_mean_and_var` (rejecting flat ROIs before enumerating candidate shifts), and `_roi_patch_shift_strips` (`tests/test_bounded_composition_drift.py`). On a `16.78 MP` (`4096×4096`, full-frame `hardware` ROI) Apple M1 (`8 GB` RAM) `/usr/bin/time -l` probe, `measure_fabric_hardware_faithfulness(...)` peak memory footprint dropped from `1,319,306,920` B (`1,258.2 MiB` on `8ff09e7`) to **`307,463,128` B (`293.2 MiB`)** (`-76.7%`, `0` swaps; max RSS `987.9 MiB` → `318.6 MiB`; `2.22 s` vs `2.80 s`) with identical outputs (`True PASS 0.0`). Reconciled `docs/project/backlog.json` to `origin/main` (`8ff09e7`, PR `#175`). `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay open.
> [Checkpoint](checkpoints/2026-12-10-bounded-roi-drift-screening.md).

> **ROI-only F4 drift screening & single-case audition metric deduplication (2026-12-10, merged PR `#175` `8ff09e7`):**
> On `work/f13-f4-roi-drift-fastpath` (based on `origin/main` `4c9616b` / PR `#173`), added `include_block_screening: bool = True` to `screen_internal_drift` (`fidelis/postprocess/roi_protection.py`), passed `include_drift_guard_mask=False, include_block_screening=False` from `_hardware_drift` (`fidelis/eval/material_metrics.py`) to skip unused full-frame `float32` guard allocation and block scanning, and added `scale_matched_metrics` reuse in `measure_pipeline_metrics` (`fidelis/eval/pipeline_metrics.py`) + `_run_single_case_audition` (`fidelis/studio/audition.py`) so single-case audition computes `F2 + F3 + F4` once instead of twice (`tests/test_bounded_composition_drift.py`, `tests/test_model_audition.py`, `tests/test_pipeline_reference_routing.py`). Directly measured on Apple M1 (`8 GB` RAM): `16.78 MP` (`4096×4096`, `128×128` hardware ROI) `measure_fabric_hardware_faithfulness(...)` dropped from `15.29 s` (`160.6 MB` peak footprint) to **`0.48 s` real** (`31.9x` speedup, `146.6 MB` peak footprint, `0` swaps) with identical output (`True 0.0`); `23.04 MP` single-case audition dropped from `73.89 s` (`2.68M` page reclaims) to **`55.01 s` real** (`-25.6%`, `1.57M` page reclaims, `0` swaps). Full suite: **`717` unittest ran (`OK, skipped=1`, `136.344 s`)**, **`149/149` pytest** (`94.70 s`), all 12 shell suites, Node syntax/DOM/contract checks (`8/8` + `1/1` + `13/13` + `native-inspection-ui.cjs`), and `git diff --check` passed. Reconciled `docs/project/backlog.json` to `origin/main` (`4c9616b`, PR `#173`). `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay open.
> [Checkpoint](checkpoints/2026-12-10-f4-roi-drift-and-audition-dedup.md).

> **Strip-bounded F4 hardware overshoot & locked-mismatch evaluation (2026-12-10, merged PR `#173` `4c9616b`):**
> On `work/f13-bounded-material-hardware-metrics` (based on `origin/main` `97068c7` / PR `#172`), replaced full-ROI `_bt709_luminance`, `cv2.dilate`/`cv2.erode`, and `float64` overshoot arrays in `_hardware_report` (`fidelis/eval/material_metrics.py`) with 256-row strip-padded `_hardware_roi_overshoot` (`np.float32(0.0)` clamping), and deferred `protected` `float32` conversion in `_locked_mismatches_without_rois` per `_STRIP_ROWS` strip (`tests/test_bounded_composition_drift.py`). On a `16.78 MP` (`4096×4096`) Apple M1 (`8 GB` RAM) `/usr/bin/time -l` probe, peak memory footprint dropped from `687,654,088` B (`655.8 MiB` on `3ff81e2`) to **`228,295,544` B (`217.7 MiB`)** (`-66.8%`, `0` swaps; `1.05 s` vs `1.44 s`) with identical outputs. Reconciled `docs/project/backlog.json` to `origin/main` (`97068c7`, PR `#172`). `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay open.
> [Checkpoint](checkpoints/2026-12-10-bounded-material-hardware-metrics.md).

> **Single-pass F3 contour excursion zero-plateau shortcut & active-row bounding (2026-12-10, on `3ff81e2`):**
> On `work/f13-contour-excursion-fastpath` (based on `origin/main` `3ff81e2` / PR `#171`), added a single-pass `zero_count` / `min_pos` shortcut in `_contour_excursion` / `_contour_excursion_bounded`, active-row `[r0, r1)` bounding in `_excursion_strips`, and empty-strip skipping in `_dilate_contour_strips` (`fidelis/eval/texture_metrics.py`, `tests/test_detail_metrics.py`). On a `16.78 MP` (`4096×4096`, `5,767,168` contour pixels) F3 excursion probe on Apple M1 (`8 GB` RAM), runtime dropped from `0.261 s` to `0.105 s` (`2.49x` speedup) with exact tuple equality. Full suite: **`713` unittest ran (`OK, skipped=1`, `139.582 s`)**, **`149/149` pytest** (`91.59 s`), all 7 shell suites, Node syntax/DOM/contract checks (`8/8` + `13/13` + `review-ui.cjs` + `native-inspection-ui.cjs`), and `git diff --check` passed. Reconciled `docs/project/backlog.json` to `origin/main` (`3ff81e2`, PR `#171`). `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay open.
> [Checkpoint](checkpoints/2026-12-10-f3-contour-excursion-fastpath.md).

> **Zero-copy RGB single-case audition & sequential F3 luminance lifetimes (2026-12-08, on `9fadda8`):**
> On `work/f13-rgb-audition-charmeuse` (based on `origin/main` `9fadda8` / PR `#170`), updated `_run_single_case_audition` (`fidelis/studio/audition.py`) to pass `input_color_order="rgb"` without `[:, :, ::-1]` BGR/RGB copies (carried forward from closed PR `#169`), and tightened `measure_oversharpening_restraint` (`fidelis/eval/texture_metrics.py`) so `y_cand` opens only after `y_bic` contour-band/highpass passes and `y_bic` closes before `y_cand` highpass/FFT (`tests/test_detail_metrics.py`, `tests/test_model_audition.py`). Directly measured on Apple M1 (`8 GB` RAM): `100 MP` F2+F3 peak memory footprint `232,507,384` B (`221.7 MiB`, `0` swaps, `-85.3%` vs `7aa8d0c`); `23.04 MP` single-case `run_model_vs_bicubic_audition(..., generate_html=True)` peak memory footprint `1,054,754,568` B (`1,005.9 MiB`, `0` swaps). Full suite: **`712/712`** unittest (`168.155 s`), **`149/149`** pytest (`83.46 s`), all 7 shell suites, Node syntax/DOM/contract checks (`22/22` + `native-inspection-ui.cjs`), and `git diff --check` passed. Reconciled `docs/project/backlog.json` to `origin/main` (`9fadda8`, PR `#170`). `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay open.
> [Checkpoint](checkpoints/2026-12-08-rgb-audition-and-f3-lifetime.md).

> **Bounded `texture_metrics` bool planes, streaming percentiles & large-ROI `material_metrics` (2026-12-08, merged PR `#170` `9fadda8`):**
> On `work/f13-bounded-texture-bools-20261208` (based on `origin/main` `1eb2e23` / PR `#168`), replaced full-frame `bool` masks (`pool_mask`, `roi_mask`, `contour_core`) and full-frame `np.concatenate` / `np.percentile` allocations in `fidelis/eval/texture_metrics.py` with `_bool_plane` memmap backing above `16_000_000` px, strip-computed ROI/pool masks, and `_bounded_strip_percentiles` (`_MAX_PERCENTILE_SAMPLES = 1_000_000`, histogram narrowing + mode-pivot plateau resolution), and bounded `_measure_fabric` / `_weave_spectrum` zero-mean buffers in `fidelis/eval/material_metrics.py` via `_float32_plane` (`tests/test_detail_metrics.py`). Directly measured on Apple M1 (`23.04 MP`, `4800×4800` with `16.81 MP` fabric ROI): `measure_scale_matched_metrics(...)` peak memory footprint dropped from `767,608,296` B (`732.0 MiB` on `7aa8d0c`/`1eb2e23`) to **`574,752,160` B (`548.1 MiB`)** (`-25.1%`, `0` swaps; max RSS `901.1 MiB` → `734.1 MiB`, `-18.5%`). Full suite: **`711/711`** unittest (`125.974 s`), **`149/149`** pytest (`68.64 s`), all 7 shell suites, Node syntax/DOM/contract checks, and `git diff --check` passed. `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay open.
> [Checkpoint](checkpoints/2026-12-08-bounded-texture-bools-percentiles.md).

> **Memmap-backed `RestorationRunner`, `MultiDiffusionTiler`, `compose_regions` & `audition.py` (2026-12-08, on `7aa8d0c`):**
> On `work/f13-memmap-runner-audition` (based on `origin/main` `7aa8d0c` / PR `#167`), added unlinked `TemporaryFile`-backed `np.memmap` buffer allocation (`alloc_array_buffer` / `copy_array_strips` in `fidelis/postprocess/regions.py`) above `16_000_000` px across `compose_regions` / `compose_regions_streaming`, `MultiDiffusionTiler.process` (`fidelis/engine/tiler.py`), padded-strip `_bicubic_upscale` and `keep_base_4x` (`fidelis/engine/restoration_runner.py`), strip-streamed `.npy` checkpoint writes (`fidelis/engine/checkpoints.py`), and `result.base_4x` reuse in `fidelis/studio/audition.py` (`tests/test_memmap_runner_audition.py`, `tests/test_model_audition.py`, `.github/workflows/ci.yml`). Directly measured on Apple M1 (`23.04 MP`): `RestorationRunner.run()` peak memory footprint dropped to **`395,019,416` B (`376.7 MiB`)** (`0` swaps, `-24.9%` vs `501.9 MiB` on `PR #164`), and `run_model_vs_bicubic_audition(..., generate_html=True)` dropped from `1,376,929,712` B (`1,313.1 MiB` on `085e2b5`) to **`1,003,833,144` B (`957.3 MiB`)** (`-27.1%`, `0` swaps). Full suite: **`710/710`** unittest (`148.729 s`), **`149/149`** pytest (`79.17 s`), all 7 shell suites, Node syntax/DOM/contract checks, and `git diff --check` passed. `MEL-66` (`F13`) remains `In Progress`; external `E2..E4` gates stay open.
> [Checkpoint](checkpoints/2026-12-08-memmap-runner-audition.md).

> **`195.1 MP` `mac_keyhole_buttonhole` `RealeSR-general-v3` (`blend0.35`) diagnostic & `backlog.json` reconciliation (2026-12-08, on `main` `085e2b5`):**
> Executed the `$0`-cost `RealeSR-general-v3` (`detail_blend_weight: 0.35`) calibration diagnostic on non-conflicted `CC0-1.0` macro case `mac_keyhole_buttonhole` (`3024×4032 → 12096×16128`, `195.1 MP`) on clean `origin/main` (`085e2b5`, `working_tree_dirty: false`) on Apple M1 (`8 GB` RAM): `871.86 s` real, `2,493,136,896` B (`2.32 GiB`) max RSS, `3,994,275,416` B (`3.72 GiB`) peak memory footprint, **`0` swaps**. Outcome: `PASS_MATERIAL_DETAIL` (`drift: PASS`, `190,512` blocks, `0` flagged, `0.0 px` max shift, `0` locked mismatches on `purl_stitch`; guarded `candidate_4x.png` bitwise equal to `bicubic_4x.png` while raw `.npy` checkpoints remain preserved separately; CRC-verified full-frame and 8 `100%`/`200%` crop PNGs; `acceptance_summary.json` stays `overall_status: "failed"`). Reconciled `docs/project/backlog.json` to `origin/main` (`085e2b5`, PR `#166`). Remaining on-disk non-conflicted calibration source `tex_charmeuse_satin` (`646.5 MP`) remains deferred on this `8 GB` RAM host (`RestorationRunner` + `audition.py` concurrent `1.81 GiB` arrays + `9.64 GiB` tiler memmaps), and external `E2..E4` gates remain open.
> [Checkpoint](checkpoints/2026-12-08-macro-keyhole-blend035.md).

> **`163.8 MP` `mac_debossed_leather_stamp` `RealeSR-general-v3` (`blend0.35`) diagnostic & `backlog.json` reconciliation (2026-12-01, on `main` `47c81fb`):**
> Executed the `$0`-cost `RealeSR-general-v3` (`detail_blend_weight: 0.35`) calibration diagnostic on non-conflicted Public-Domain macro case `mac_debossed_leather_stamp` (`3917×2614 → 15668×10456`, `163.8 MP`) on clean `origin/main` (`47c81fb`, `working_tree_dirty: false`) on Apple M1 (`8 GB` RAM): `474.60 s` real, `2,454,831,104` B (`2.29 GiB`) max RSS, `4,346,811,240` B (`4.05 GiB`) peak memory footprint, **`0` swaps**. Outcome: `PASS_MATERIAL_DETAIL` (`drift: PASS`, `160,230` blocks, `0` flagged, `0.0 px` max shift, `0` locked mismatches; guarded `candidate_4x.png` bitwise equal to `bicubic_4x.png` while raw `.npy` checkpoints remain preserved separately; CRC-verified full-frame and 8 `100%`/`200%` crop PNGs; `acceptance_summary.json` stays `overall_status: "failed"`). Reconciled `docs/project/backlog.json` to `origin/main` (`47c81fb`, PR `#164`/`#165`). Remaining on-disk calibration sources (`mac_keyhole_buttonhole` `195.1 MP`, `tex_charmeuse_satin` `646.5 MP`) require freeing disk headroom (`1.6 GiB` free on `/` after this run), and external `E2..E4` gates remain open.
> [Checkpoint](checkpoints/2026-12-01-macro-debossed-blend035.md).

> **Strip-streaming `RestorationRunner`, `compose_regions` & plateau-safe ROI protection (2026-12-01, PR `#164` on `b84bbed`):**
> On `work/f13-bounded-runner-roi-20261201` (rebased onto `origin/main` `b84bbed` / PR `#165`),
> added 256-row `compose_regions_streaming` / `strip_masks_fn` (`fidelis/postprocess/regions.py`),
> strip-only `build_roi_guard_receipt`, plateau-peeling `_bounded_sobel_percentile_95` (`_MAX_PERCENTILE_SAMPLES = 1_000_000`,
> fixing Codex P2 on flat/edge plateaus), absent-optional-mask preservation via `_validate_optional_mask` (fixing Codex P2 on
> zero-plane allocations), and strip `lock_from_rois` drift screening (`fidelis/postprocess/roi_protection.py`),
> plus strip-callback texture guard composition in `fidelis/engine/restoration_runner.py`
> (`tests/test_bounded_composition_drift.py`). Directly measured on Apple M1 (`23.04 MP`, `fc0009e` baseline vs branch):
> `RestorationRunner.run()` peak memory footprint dropped from `1,076,987,440` B (`1027.1 MiB`) to **`526,238,968` B (`501.9 MiB`)** (`-51.1%`, `0` swaps),
> and `run_model_vs_bicubic_audition(..., generate_html=True)` dropped from `1,162,086,032` B (`1.08 GiB`) to **`814,105,968` B (`776.4 MiB`)** (`-29.9%`, `0` swaps).
> Full suite: **`705/705`** unittest (`124.709 s`), **`149/149`** pytest (`78.42 s`), all 7 shell suites, Node syntax/DOM/contract checks, and `git diff --check` passed.
> `MEL-66` (`F13`) remains `In Progress`; `E2..E4` external gates stay open.
> [Checkpoint](checkpoints/2026-12-01-strip-streaming-runner-roi.md).

> **Macro `RealeSR-general-v3` (`blend0.35`) batch1 evidence & `audition-melato.py` fail-closed gate fix (2026-12-01, merged PR `#165` `b84bbed`):**
> Recorded the completed `$0`-cost two-case macro calibration diagnostic from
> `2aa88e4` (`mac_woven_neck_label` `3236×2000 → 12944×8000` / `103.5 MP` and
> `mac_twin_needle_topstitch` `2200×3300 → 8800×13200` / `116.2 MP` under
> `RealeSR-general-v3`, `detail_blend_weight: 0.35`): both passed
> `PASS_MATERIAL_DETAIL` (`0` locked mismatches, `0.0 px` max shift, CRC-verified
> full-frame and `100%`/`200%` crop PNGs, guarded outputs bitwise equal to
> `bicubic_4x.png` while raw `.npy` checkpoints remain preserved separately;
> `acceptance_summary.json` stays `overall_status: "failed"`). Fixed
> `_automated_gate_flags` in `scripts/audition-melato.py` so `None` or
> non-dict `detail_metrics` entries fail closed instead of raising
> `AttributeError`, with regression coverage in `tests/test_audition_receipt.py`.
> [Checkpoint](checkpoints/2026-12-01-macros-blend035-batch1.md).

> **Bounded `RestorationRunner`, ROI protection, `compose_regions` & audition memory (2026-12-01, merged PR `#163` `fc0009e`):**
> On `work/f13-bounded-runner-roi-memory`, added `return_alpha=False` to `compose_regions`
> (`fidelis/postprocess/regions.py`), eliminated redundant full-frame `float32`/`bool` mask
> allocations with `include_masks` / `include_drift_guard_mask` flags in `fidelis/postprocess/roi_protection.py`, skipped
> texture-mask/composition allocations on preserve-only ROIs and shortened mask lifetimes in
> `fidelis/engine/restoration_runner.py`, and released `result.raw_candidate` immediately after
> raw oversharpening screening in `fidelis/studio/audition.py` (`tests/test_bounded_composition_drift.py`,
> `tests/test_model_audition.py`). `23.04 MP` end-to-end audition probe peak memory footprint
> dropped from `2,091,289,048` B (`1.95 GiB`) on `4aa8881` to **`1,662,289,936` B (`1.55 GiB`)**
> with `texture_allowed` + `preserve` ROIs (`-20.5%`) and **`861,242,952` B (`821.3 MiB`)**
> on preserve-only ROIs (`-58.8%`, `0` swaps). Full suite: **`700/700`** unittest (`132.868 s`),
> **`149/149`** pytest (`80.22 s`), all 6 shell suites, Node syntax/DOM/contract checks, and
> `git diff --check` passed. `MEL-66` (`F13`) remains `In Progress`; `E2..E4` external gates stay open.
> [Checkpoint](checkpoints/2026-12-01-bounded-runner-roi-memory.md).

> **Audition HTML crop-link encoding fix & `main` (`4aa8881`, PR #161) reconciliation (2026-12-01, merged PR `#162` `0cfa258`):**
> Reconciled `docs/project/STATUS.md`, `docs/project/HANDOFF.md`, and `docs/project/backlog.json`
> to `origin/main` (`4aa8881`, including PR #158 `4cab7b5`, PR #159 `e86641c`,
> PR #160 `e8e4308`, and PR #161 `4aa8881`), and fixed the unresolved Codex P2 finding from PR #159 in
> `fidelis/studio/audition.py` (`_format_crop_href` now percent-encodes relative
> POSIX crop links via `urllib.parse.quote(..., safe="/")` so `#`, `?`, `%`, and
> spaces resolve cleanly alongside `Path.as_uri()`). Added regression coverage in
> `tests/test_model_audition.py` (`test_render_audition_html_percent_encodes_crop_hrefs`).
> External `E2..E4` gates remain open (`127.0.0.1:8188` ComfyUI unreachable,
> `mel_032` + `14/60` corpus slots missing, `12` cross-split conflicts,
> paid Clarity/Krea comparators deferred under `$0` policy, no physical Android/iOS
> touch hardware, 30-case blind dual-reviewer ballots & owner release signoff open).

> **Audition streaming full-frame PNGs, deferred `bicubic_rgb` & PR #159/#160 landing (2026-12-01, merged PR #161 `4aa8881`):**
> Fixed Codacy (`_render_case_crops` helper) and merged PR #159 (`e86641c`, streaming
> zoomed crops + bounded HTML inline report size), rebased and merged PR #160 (`e8e4308`,
> bounded `F2`/`F3` strip/memmap `texture_metrics`), and verified Linear `MEL-66` (`F13`)
> remains `In Progress`. On `work/resume-20261201`, added `_write_rgb_png_file`
> (`write_rgb_png` row streaming without full-frame Pillow copies) and deferred
> `bicubic_rgb` until after `RestorationRunner.run()` in `fidelis/studio/audition.py`
> (`tests/test_model_audition.py`). Full suite: **`698/698`** unittest (`253.429 s`),
> **`149/149`** pytest (`86.34 s`), `smoke-test.sh`, `test-web-ui.sh`,
> `test-audition-report.sh`, `test-batch-audition.sh`, `test-release-pipeline.sh`,
> `node --check fidelis/studio/editor.js`, `git diff --check`; `23.04 MP` end-to-end
> audition probe (`~775.8 MiB` max RSS, `0` swaps, CRC-verified PNGs, `8,053` B HTML).
> `E2..E4` external gates remain open.
> [Checkpoint](checkpoints/2026-12-01-audition-streaming-png-and-pr159-160.md).

> **Bounded F2/F3 texture-metrics memory & `MEL-66` Linear sync (2026-12-01, merged PR #160 `e8e4308`):**
> Bounded `fidelis/eval/texture_metrics.py`, `detail_metrics.py`, and `material_metrics.py`
> with strip-based `uint8`/float finiteness checks (`_all_finite`), 256-row padded
> OpenCV Sobel/GaussianBlur/dilate/erode strips, sequential `y_bic`/`y_cand` lifetimes,
> and `np.memmap` float32 planes above `16_000_000` px with exact bit-for-bit parity
> against `origin/main` (`693/693` unittest, `149/149` pytest, `test-web-ui.sh`,
> `smoke-test.sh`, `23.04 MP` peak memory footprint reduced from `~978.6 MiB` to
> `~549.5 MiB`). Restored Linear `MEL-66` (`F13`) from `Done` back to `In Progress`.
> [Checkpoint](checkpoints/2026-12-01-bounded-texture-metrics.md).

> **198.7 MP `tex_cotton_twill_chino` `RealeSR-general-v3` (`blend0.35`) diagnostic & bounded tiler/blend memory (2026-12-01, `ce11c96` on `main` `23ca4e0`):**
> Bounded `MultiDiffusionTiler.process` (`fidelis/engine/tiler.py`, row-mapped `np.memmap`
> above `16 MP` + strip-wise normalization) and `RealESRGANNCNNBackend.restore`
> (`fidelis/studio/hybrid_texture.py`, 256-row strip `detail_blend_weight` blend) with
> bitwise-parity tests (`693/693` unit tests, `149/149` pytest suites, `tests/smoke-test.sh`,
> `tests/test-web-ui.sh`, `git diff --check`). Evaluated `tex_cotton_twill_chino`
> (`4351×2854 → 17404×11416`, `198.7 MP`, `diagonal_wale` `48.99%` texture ROI) via
> `scripts/audition-melato.py --backend realesrgan_ncnn --model-id RealeSR-general-v3 --detail-blend-weight 0.35`
> (`$0` API cost, `1833.92 s`, `2,321,268,736` bytes / ~2.16 GiB peak RSS, `0` swaps).
> Automated outcome: **`PASS_MATERIAL_DETAIL`** (`drift: PASS`, `194,208` blocks, `0` flagged,
> `0.0 px` max shift, `0` locked mismatches; `F2` var `1.022967`, midband `1.021798`;
> `F3` overshoot frac `0.012022`, nyquist gain `0.852485`; `F4` weave orient `0.992923`,
> FFT `1.0`, energy `1.005467`). Both `17404×11416` PNGs passed `inspect_cached_generated_png(..., verify_crc=True)`.
> `acceptance_summary.json` stays `overall_status: "failed"` (`unfrozen_diagnostic_no_human_review`,
> `ballots: []`, `12` cross-split conflicts). [Evidence](checkpoints/2026-12-01-twill-198mp-realesr-blend035.md).

> **Multi-case `RealeSR-general-v3` (`blend0.35`) calibration diagnostic (2026-12-01, clean main `df681e1`):**
> Evaluated `tex_boucle_tweed` (`895×677 → 3580×2708`, `tweed_dye` `63.93%` texture ROI)
> and `mac_two_way_brass_zip` (`1066×1600 → 4264×6400`, `zip_teeth` `must_lock_base: true`)
> via `scripts/audition-melato.py --backend realesrgan_ncnn --model-id RealeSR-general-v3 --detail-blend-weight 0.35`
> (`$0` API cost, `135.60 s`, `1,469,677,568` bytes peak RSS, `0` swaps). Automated
> outcome: **`PASS_MATERIAL_DETAIL`** (`2/2` passed). On `tex_boucle_tweed`, the
> `blend0.35` interior pass passed all gates (`drift: PASS`, `9,520` blocks, `0` flagged;
> `F2` var `1.130037`, midband `1.082876`; `F3` overshoot frac `0.022333`, nyquist gain
> `1.081349`; `F4` weave orient `0.988365`, FFT `0.998667`, energy `1.000976`). On
> `mac_two_way_brass_zip` (no `texture_allowed` ROIs), guarded `candidate_4x.png`
> remained bitwise equal to `bicubic_4x.png` (`0` locked mismatches, proving fail-closed
> unknown-region & locked-ROI preservation while `raw_candidate.npy` is saved separately).
> `acceptance_summary.json` stays `overall_status: "failed"` (`unfrozen_diagnostic_no_human_review`,
> `ballots: []`, `12` cross-split conflicts). [Evidence](checkpoints/2026-12-01-boucle-tweed-and-zip-blend035.md).

> **Cashmere blend 0.35 checkpoint replay (#155, 2026-12-01, clean main `f23d8b7`):**
> After disk headroom recovered to ~17.0 GiB, verified the raw checkpoint hashes
> (`raw_candidate.npy`, `bicubic_base.npy`, `checkpoint_receipt.json`) and replayed
> the `tex_cashmere_cable_knit` `RealeSR-general-v3` (`detail_blend_weight: 0.35`)
> evaluation via `--replay-checkpoint-dir` (`inference_executed: false`, `25.01 s`,
> `894,484,480` bytes peak RSS, `0` swaps). Automated outcome: `PASS_MATERIAL_DETAIL`
> (`drift: PASS`, `9,605` blocks, `0` flagged, `0.0 px` max shift; `F2` var
> `1.086588`, midband `1.090657`; `F3` overshoot frac `0.014573`, nyquist gain
> `0.885539`; `F4` weave orient `0.994047`, FFT `0.999964`, energy `1.011913`),
> while `acceptance_summary.json` remains `overall_status: "failed"`
> (`unfrozen_diagnostic_no_human_review`, no human ballots, `12` cross-split
> conflicts). Original failed `blend1.0` run and interrupted raw checkpoint dir
> remain preserved untouched. [Evidence](checkpoints/2026-12-01-cashmere-blend035-replay.md).

> **New quality evidence (#152/#153, 2026-11-28, clean main `32eab0f`):** Actual
> full-resolution RealeSR cashmere calibration run completes in 38.214 s but
> fails halo/ringing and geometry gates. Separate 2700×3600 baseline/candidate,
> raw checkpoints and randomized calibration review files retained; no human
> review. Compact diffusion alternatives remain preflight-only due measured
> RAM/disk headroom. [Evidence](checkpoints/2026-11-28-cashmere-and-local-texture.md).

> **Autonomous resume audit & main reconciliation (2026-11-28, base `main` `43d9c5c`):**
> Audited `origin/main` (`43d9c5c`, after PR #143–#150 merged with green GitHub
> Actions `Fidelis CI` and `Browser acceptance report integrity`), open GH issues
> (`#134`, `#11`), and Linear `P-MEL-3`. Reconciled `docs/project/backlog.json`
> to `43d9c5c` (updating `F15` evidence with `#147`/`#149` and `F08`/`F08-B` with
> `2026-11-28` Chrome `158.0.8127.88` CDP re-verification). Full local verification
> on `43d9c5c`: **691/691** Python unit tests (`158.806 s`), **149/149** pytest
> protocol/regression/E2E tests (`94.57 s`), `22/22` `test_browser_acceptance_report.mjs`,
> `review-ui.cjs`, `test-studio-interactions.cjs`, `native-inspection-ui.cjs`,
> `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-release-pipeline.sh`,
> `tests/test-vosr-sweep.sh`, `tests/test-pipeline-instrumentation.sh`, and
> `tests/test-browser-acceptance.sh` (`Google Chrome 158.0.8127.88` CDP on
> `darwin arm64`, `0` defects). Host capability check on 2026-11-28: Apple M1
> (`8 GB` unified RAM), `2.1 GiB` free disk on `/`, `ncnn_executable: true`,
> `torch_importable: false` in `.venv` (`torch 2.15.0` MPS in
> `~/.local/share/fidelis/release-agent-src/.venv`), `nvidia_smi_present: false`,
> `127.0.0.1:8188` ComfyUI unreachable (`ConnectError`), no ComfyUI or SDXL
> checkpoints on disk, `adb` and `idevice_id` absent, `validate-corpus-manifest.py
> --verify-files --master-root ~/melato-corpus/fidelis` failing on missing
> off-repo `por_deep_skin_studio` (`mel_032`), `check-source-split-isolation.py`
> `blocked` (`113` unique hashes, `12` conflicts, `14` unknown hashes), and
> `audit-release-readiness.py --allow-blocked` reporting `E2_live_inference_verified`
> (`overall_status: blocked_release_gates`, `ready_for_release: false`). Remaining
> open gates (`F05`, `F06`, `F07`, `F08`, `F12`, `F13`/`#134`, `F16`) require
> external hardware/disk/ComfyUI SDXL weights, missing `14/60` corpus slots +
> `mel_032` recovery + `#134` split resolution, paid Clarity/Krea comparators,
> physical Android/iOS touch hardware review, 30-case blind dual-reviewer ballots,
> and final creative/release signoff.

> **Native preview bootstrap (#149, 2026-11-28):** Pinned both native archive,
> executable and notice identities; added no-overwrite macOS arm64 bootstrap with
> only the cleared RealeSR model. Actual new archive/new native home completed
> real local preset, region reblend and export: 588,000 protected pixels, zero
> mismatches, established export hash reproduced. Fifteen native/wrapper tests
> plus provenance, redistribution and packaging tests pass. Owner runtime is
> untouched; no whole-machine or quality/release approval is claimed.
> [Evidence and limits](checkpoints/2026-11-28-native-preview-bootstrap.md).

> **Offline dependency installation (#147, 2026-11-28):** Added a packaged
> hash-locked local-wheel installer with no overwrite/fallback, local dependency
> consistency and exact import/version checks. Actual fresh archive environment
> completed real NCNN/region/export, 588,000 protected pixels and zero mismatches.
> Eleven installer and seven packaging tests pass. Existing Python/native runtime
> are prerequisites; this is not whole-machine bootstrap or release approval.
> [Evidence and limits](checkpoints/2026-11-28-offline-python-install.md).

> **Current clean archive API workflow (#145, 2026-11-27):** Audited `8d621e2`
> archives, extracted into a new directory and installed documented dependencies
> in a fresh Python environment. Real local Fast_Fidelity/RealeSR NCNN plus
> region protection/reblend/export completed in 6.817 s; 588,000 protected pixels,
> zero mismatches. Export is byte-identical to the older verified workflow.
> Cache-only dependency installation failed; registry downloads and an existing
> NCNN runtime were used. No offline-install, human/device or quality verdict.
> [Receipt, hashes and limits](checkpoints/2026-11-27-current-archive-workflow.md).

> **198.7 MP twill raw-checkpointed evaluation (`#129`/`#135`, 2026-11-27, base `main` `b414a90`):**
> Completed the full `17404×11416` (`198,684,064` px) `tex_cotton_twill_chino`
> raw-checkpointed SwinIR evaluation on clean `main` (`b414a905337719ab1db2163641d9ea41beb36463`,
> `working_tree_dirty: false`) on Apple M1 (`8 GB` unified RAM): `torch_spandrel`
> MPS (`tile_core=192`, `tile_context=32`, `345` tiles, `swinir-lightweight-div2k-x4`)
> persisted `raw_candidate.npy` and `bicubic_base.npy` (`596,052,320` bytes each) plus
> `checkpoint_receipt.json` (`sha256: 52a7c310...`) prior to a server restart, and
> `--replay-checkpoint-dir` (`inference_executed: false`, `checkpoint_replayed: true`)
> completed the full bounded evaluation in `1195.33 s` wall time at **`2,769,731,584` bytes
> (`2.58 GiB`)** peak RSS (`0` process swaps). Outcome: `PASS_MATERIAL_DETAIL` (`drift: PASS`,
> `194,208` blocks, `0` flagged, `0.0 px` max shift, `0` locked mismatches; `F2` var `1.515784`,
> midband `1.767068`; `F3` overshoot `0.085335`, nyquist gain `0.796678`; PR #133 `F4` weave
> orient `0.981975`, FFT `1.000002`, energy `1.015712`). Both `17404×11416` PNGs passed
> `inspect_cached_generated_png(..., verify_crc=True)` while default Pillow `Image.open`
> continued raising `DecompressionBombError`. `acceptance_summary.json` reports
> `automated_detail_gates.passed: true` and `overall_status: "failed"` (`unfrozen_diagnostic_no_human_review`).
> See [2026-11-27 twill checkpoint](checkpoints/2026-11-27-twill-198mp-raw-checkpoint-eval.md).
> Remaining external `E2..E4` gates stay open: `#134` owner manifest split/slot
> reconciliation, `F06`/`F05`/`F07` live ComfyUI SDXL GPU workflow & commercial license
> clearance, `F12` remaining `14/60` corpus slots & paid Clarity/Krea comparators,
> `F08`/`F15` physical Android/iOS touch QA, and `F13`/`F16` 30-case blind ballots &
> dual-owner release signoff.

> **Source-evidence plan, corpus audit & backlog/Linear reconciliation (`#134`, 2026-11-26, base `main` `7336376`):**
> Published the in-repo historical source-evidence plan and corpus-slot resolution
> protocol in [source-evidence plan](checkpoints/2026-11-26-source-evidence-plan.md)
> against `main` `7336376` (`#141`), classifying all `12` cross-split source-SHA
> conflicts (`check-source-split-isolation.py`: `status: blocked`, `113` unique
> source hashes, `12` conflicts, `14` unknown hashes, `0` errors), the `5`
> cross-role `por_held_high_iso_backstage` / `mel_014` runs (`bd1249a6...`), and
> the `4` repeated held-out diagnostic runs on `por_held_glasses_reflection` /
> `mel_056` (`6a466d2f...`) without mutating frozen splits or historical artifacts.
> Reconciled `docs/project/backlog.json` to `7336376` and restored auto-closed
> Linear `MEL-63` (`F12`) back to `In Progress`. Audited remaining `14/60` missing
> corpus slots across Wikimedia Commons, Openverse (`cc0,pdm`), Cleveland Museum
> of Art, and Poly Haven with zero spec-compliant matches found without weakening
> fiber, construction, or model-release rules. Host check on 2026-11-26:
> `ncnn_executable: true`, `torch_importable: false`, `nvidia_smi_present: false`,
> `127.0.0.1:8188` unreachable, `adb`/`idevice_id` absent, `5.2 GiB` free on `/`,
> and `validate-corpus-manifest.py --verify-files` fails on missing off-repo
> `por_deep_skin_studio` (`mel_032` / `648676378_1791816552214174.jpg`). Remaining
> external `E2..E4` gates stay open: `#134` owner slot/manifest reconciliation,
> `#129`/`#135` full 198.7 MP twill evaluation, `F06` live SDXL GPU workflow,
> `F12` remaining `14/60` slots & Clarity/Krea comparators, `F13` blind
> dual-reviewer ballots, `F08`/`F15` physical mobile touch QA, and `F16` owner
> release signoff.

> **F12 / MEL-63 cashmere cable-knit corpus fill (2026-11-26, base `main` `33b6045`):**
> Merged PR #140 into `main` (`33b6045`) and populated `tex_cashmere_cable_knit`
> (`calibration`, `textiles`) in `experiments/corpus_manifest.json` with a
> visually inspected (full-frame and 1:1 native ROI crop), SHA-256-verified
> CC0-1.0 photograph from the FIDM Museum via Wikimedia Commons
> (`File:2015_Rick_Owens_man%27s_jumpsuit,_Sphinx_collection,_cashmere_knit_04.jpg`,
> off-repo `cc0_wikimedia_rick_owens_cashmere_knit_04.jpg`, `675×900` sRGB 8-bit,
> SHA-256 `6af1b25db499aad3dc1271805ad2098a6f26175f9dd8eb4e054a0fc33b43c2fc`,
> `yarn_twist` `bbox_norm [0.15, 0.15, 0.85, 0.85]`). Frozen 60-case readiness
> is now **46/60** (`calibration 25/30`, `held_out 21/30`; `textiles 10/12`,
> `macros 9/12`, `packshot_edge 9/12`, `portraits 10/12`, `apparel_model 8/12`;
> `14` missing slots retained without weakening material, construction, or
> model-release criteria). Remaining external `E2..E4` gates stay open: live
> SDXL GPU ComfyUI texture workflow (`F06` / `MEL-60`), remaining `14/60`
> corpus slots & paid Clarity/Krea comparator runs (`F12` / `MEL-63`), full
> 198.7 MP `tex_cotton_twill_chino` raw-checkpointed evaluation (`#129`/`#135`
> — deferred while `/` has `6.3 GiB` free), `#134` historical source-evidence
> plan, 30-case blind dual-reviewer ballots (`F13` / `MEL-66`), physical
> Android/iOS touch review (`F08` / `MEL-59`), and owner release signoff (`F16` / `MEL-68`).

> **Autonomous resume audit & backlog/Linear reconciliation (2026-11-26, base `main` `9da54cc`):**
> Audited `origin/main` (`9da54cc`, after PR #139 `#134` enforcement merged with
> all CI/Codacy checks passing), open GH issues (`#129`, `#134`, `#135`, `#11`),
> and Linear `P-MEL-3`. Reconciled `docs/project/backlog.json` to `9da54cc`
> (`F12-A` / `MEL-79` marked `Done` matching Linear; `45/60` corpus slots and
> `F05`/`F12`/`F13`/`F16` evidence updated) and restored auto-closed Linear
> issues `MEL-58` (`F05`), `MEL-63` (`F12`), `MEL-66` (`F13`), and `MEL-68`
> (`F16`) from `Done` back to `In Progress` matching open `E2..E4` gates. Host
> capability check on 2026-11-26: `ncnn_executable: true`, `torch_importable:
> false`, `nvidia_smi_present: false`, `127.0.0.1:8188` (`ComfyUI`) unreachable,
> `adb` and `idevice_id` absent, and `6.2 GiB` free on `/` (`8 GB` unified RAM),
> blocking the full 198.7 MP `tex_cotton_twill_chino` raw-checkpointed
> evaluation (`#129`/`#135`), live SDXL GPU texture workflow (`F06`), and
> physical mobile touch acceptance (`F08`). Release readiness audit reports
> `overall_status: blocked_release_gates`, `certified_evidence_level:
> E2_live_inference_verified`, `ready_for_release: false`; source-SHA split
> preflight remains `blocked` (`112` unique source hashes, `12` cross-split
> conflicts, `15` unknown hashes).

> **Source-SHA acceptance & audition enforcement (#134, 2026-11-26):**
> Extended `fidelis/eval/quality_acceptance.py` (`evaluate_held_out_acceptance`,
> `scripts/evaluate-quality-acceptance.py --manifest`), `fidelis/studio/audition.py`,
> `fidelis/eval/blind_review.py`, and `scripts/audition-melato.py` (`--split-preflight-manifest`,
> `--enforce-split-isolation`) using `collect_source_split_index` in
> `fidelis/eval/source_split_preflight.py`. Aliased held-out IDs sharing a
> calibration or cross-split source SHA-256 now fail closed with
> `split_contamination_detected`, audition reports/answer keys/receipts record
> measured `source_sha256`, and `audition-melato.py` blocks conflicted cases
> before inference. No frozen splits, thresholds, or historical artifacts were
> altered. [Checkpoint receipt](checkpoints/2026-11-26-source-hash-acceptance-guard.md).

> **Cached PNG validation & raw inference checkpoints (#135, 2026-11-26):**
> Added `inspect_cached_generated_png` / `read_cached_generated_png` in
> `fidelis/studio/png.py` (validates PNG `IHDR` native dimensions/mode/CRC/IEND
> without modifying global `Image.MAX_IMAGE_PIXELS` or public 16 MP/40 MP upload
> limits) and `fidelis/engine/checkpoints.py` + `fidelis/engine/checkpoint_replay.py` (`raw_checkpoint_callback` inside
> `RestorationRunner.run()` immediately after `backend.restore()` + shape check,
> atomic `raw_candidate.npy` + `bicubic_base.npy` + `checkpoint_receipt.json`
> last, and `CheckpointRestorationBackend` / `--replay-checkpoint-dir` with
> `inference_executed: false`, `allow_pickle=False`, mmap extent/SHA validation,
> separate `generation_identity` vs `evaluation_identity`, and rejection of
> guarded `candidate_4x.png`, partial publication, path escape, and identity
> tampering). Verified: **661/661** Python unit tests (including 6 new tests in
> `tests/test_cached_png_and_raw_checkpoints.py` and real `17404×11416`
> preserved twill PNG validation), `tests/test-web-ui.sh`, `tests/smoke-test.sh`,
> `tests/test-release-pipeline.sh`, and `git diff --check`.
> [Checkpoint receipt](checkpoints/2026-11-26-cached-png-and-raw-checkpoints.md).

> **Source-SHA split detector (#134, 2026-11-25):** Explicit manifest preflight
> detects aliases across cases/assets and fails closed on conflicting, invalid or
> unknown identities. Actual inventory result: blocked, 12 split conflicts,
> 15 unknown hashes; no records relabelled. Eight new plus 35 adjacent regressions
> pass. [Usage, actual result and limits](checkpoints/2026-11-25-source-split-preflight.md).

> **Native execution / integrity follow-up (2026-11-25):** #133 merged at
> `5099a7a` after 647 local tests (four skips) and required CI. Actual M1 MPS
> twill inference saved separate 198.7MP candidate/bicubic PNGs; evaluation was
> prematurely interrupted by the agent after an incorrect report-path inference,
> with no quality verdict. Nine approved exact assets are recovered (new mel096
> is synthetic, not GT). Source-hash split exposure needs #134 preflight work;
> #135 tracks raw checkpoints/cached reading. Fixed corpus availability remains
> 45/60. [Evidence and next actions](checkpoints/2026-11-25-native-execution-evidence.md).

> **F13 weave precision correction (#129, 2026-11-25):** Retained disk-backed
> FFT processing while restoring the original shifted C-order NumPy sums, BLAS
> norms and scalar precision. In a 2048×3072 M1 probe, previous bounded coherence
> `0.9950470357729967` returns to reference `0.9950751066207886`, with energy
> ratio also exactly matching the reference. Corrected peak RSS was 258,736,128
> bytes, versus 637,206,528 for the original full-array calculation; extra I/O
> increased operation time. Thresholds remain `0.75`/`0.90`, and no image/model
> quality or release acceptance is claimed.
> [Precision evidence and limits](checkpoints/2026-11-25-weave-precision.md).

> **F13 bounded composition, drift & F4 material metrics (#129, 2026-11-25):**
> Bounded `compose_regions` (`fidelis/postprocess/regions.py`, 256-row strips),
> `build_roi_protection_masks` / `screen_internal_drift`
> (`fidelis/postprocess/roi_protection.py`, padded strip/window Sobel + SSD),
> `RestorationRunner` semantic mask allocation, and F4
> `measure_fabric_hardware_faithfulness` (`fidelis/eval/material_metrics.py` +
> `spectral_weave_coherence` in `fidelis/eval/spectral_memory.py`) without
> changing dimensions, thresholds, or locked-pixel invariants. Measured M1 probes:
> `4096×6144` `compose_regions` + `screen_internal_drift` peak RSS `2,255,323,136
> -> 1,584,201,728` bytes (`21.637 s`); `2048×3072` F4 with `2048×2048` fabric
> ROI peak RSS `1,124,876,288 -> 623,493,120` bytes (`5.563 s`). Issue #129 and
> the full 198.7 MP twill execution remain open.
> [Memory checkpoint](checkpoints/2026-11-25-evaluation-memory.md).

> **F12 / MEL-63 silk charmeuse & bouclé tweed corpus fill (2026-11-25):**
> Based on `main` `1e40d8b`, populated two visually inspected, SHA-256-verified
> Public-Domain off-repo textile photographs in `experiments/corpus_manifest.json`:
> (1) `tex_charmeuse_satin` (`calibration`, `textiles`) using Rijksmuseum
> `BK-1978-283-A` (*Bruidsjapon van crème charmeuse zijde met lange sleep*,
> 1939, Public domain, off-repo `pd_rijksmuseum_charmeuse_bk_1978_283_a.jpg`,
> `5588×7231` untagged sRGB 8-bit, SHA-256
> `6beccb70ccbdfc9cc9f01557e4df344ff73910b912cc1ab58eb99be2850cface`,
> `satin_sheen` `bbox_norm [0.34, 0.45, 0.66, 0.88]`), and (2) `tex_boucle_tweed`
> (`calibration`, `textiles`) using Wikimedia Commons `File:Boucle_fabric.jpg`
> (`PD-self`, `70% wool / 25% acrylic / 5% nylon`, off-repo
> `pd_wikimedia_boucle_fabric.jpg`, `895×677` sRGB 8-bit, SHA-256
> `8f8cae1fb04202a28a9a92a616e70eeefc33ed1d288aa83fa2bb5bad0c1ab765`,
> `tweed_dye` `bbox_norm [0.1, 0.1, 0.9, 0.9]`). Frozen 60-case manifest
> readiness is now **45/60** (`calibration 24/30`, `held_out 21/30`; `textiles
> 9/12`, `macros 9/12`, `packshot_edge 9/12`, `portraits 10/12`, `apparel_model
> 8/12`; `15` missing slots retained without weakening material, construction,
> colour, or model-release requirements). Preserved the historical Poly Haven
> `wool_boucle` candidate rejection in
> `experiments/corpus_material_candidate_reviews.json`. Remaining external gates:
> `F06` live SDXL GPU workflow/weights, remaining `15` corpus slots & paid
> Clarity/Krea comparator runs (`F12`), 30-case blind dual-reviewer ballots &
> owner creative signoff (`F13`), physical Android/iOS touch review (`F08`), and
> dual-owner release signoff (`F16`).

> **F13 / F05 multi-category calibration & SwinIR provenance review (2026-11-25):**
> Pinned `swinir-lightweight-div2k-x4` (`09fad24e32ae62722e1a055efde9921328f4137981bab0a42a4a3a806306c58e`) in `config/model-provenance-v1.json` with `commercial_status: "unclear_terms_review_required"` and `production_terms_cleared: false`: the SwinIR repository declares `Apache-2.0` (`https://github.com/JingyunLiang/SwinIR/blob/main/LICENSE`), and the official DIV2K page (`https://data.vision.ee.ethz.ch/cvl/DIV2K/`, License section) limits dataset access to academic research; neither cited primary source explicitly states that the released checkpoint is itself non-commercial or necessarily requires retraining, so checkpoint/data obligations remain unresolved and commercial shipping stays excluded. Also executed side-by-side Apple M1 calibration (`$0`) for `SwinIR-lightweight-DIV2K-x4` (MPS tiled `tile_core=192, tile_context=32`) vs `RealeSR-general-v3` on frozen `macros` calibration case `mac_two_way_brass_zip` and the `cc0_polyhaven_wool_boucle_2k.jpg` looped-knit candidate diagnostic (note: `tex_boucle_tweed` was restored to missing in `1e28ab8`, so the Poly Haven wool-bouclé run is a textile candidate diagnostic only and does not claim fixed-slot coverage). Both candidates preserved `0` locked pixel mismatches but reported `FAIL_SHARPENING_ONLY` (`SwinIR`: `p95 35.00` / `frac 0.2789` on raw `zip_teeth` and `5.71` / `0.0987` on `wool_boucle`; `RealeSR`: `p95 19.98` / `0.1640` on raw `zip_teeth` and `15.00` / `0.2886` + `37/81,408` drift blocks on `wool_boucle`), confirming neither promotes without structural locks and further tuning. See [SwinIR calibration checkpoint](checkpoints/2026-11-25-swinir-calibration.md). Remaining `E2..E4` external gates stay open: live GPU ComfyUI SDXL workflow (`F06`), 60-case corpus completion (`43/60`) & Clarity/Krea APIs (`F12`), 30-case blind dual-reviewer ballots & owner creative signoff (`F13`), physical mobile touch review (`F08`), and dual-owner release signoff (`F16`).

> **F13 native-grid evaluation memory (#129, 2026-11-25):** Removed full-RGB
> float32 luminance temporaries, made F2/F3 high-pass evaluation sequential, and
> added a scratch-backed FFT for large spectra without changing dimensions,
> windows, frequency bands or thresholds. Actual 2048×3072 M1 spectral probe:
> peak RSS 484,360,192 -> 129,286,144 bytes; max relative mean difference about
> 2.8e-8. Retained guarded 4264×6400 zipper pixels completed F2/F3 in 7.127 s,
> peak RSS 1,516,470,272 bytes. Their inputs are identical after protection;
> this does not override the raw model's `FAIL_SHARPENING_ONLY` result.
> [Checkpoint and remaining full-twill work](checkpoints/2026-11-25-evaluation-memory.md).

> **F13 diagnostic receipt correction (#127, 2026-11-25):** Confirmed that the
> audition CLI filled release receipt fields with placeholder hashes and asserted
> `recipe_frozen: true` for an unfrozen single-case diagnostic. Replaced these
> with measured input hashes/runtime/code metadata and an explicit missing corpus
> lock / unfrozen recipe. A separate `audition_receipt.json` retains the full
> metadata. The real CLI smoke run still reports `blocked_incomplete_evidence`,
> now with an incomplete receipt instead of a false completeness claim. Historical
> image outputs and measured failures remain evidence; historical placeholder
> receipts must not qualify a release. Four receipt regressions and nine acceptance
> tests passed; model audition integration results are recorded in the PR.

> **F12 / MEL-63 cotton chino twill fill & PR #124 merge (2026-11-25):** Merged
> PR #124 (`03e6170`) to `main` (`42/60`) and populated `tex_cotton_twill_chino`
> (`calibration`, `textiles`) with a visually inspected (full-frame and 1:1 crop),
> SHA-256-verified `CC0-1.0` macro photograph (`Chino_pants_close-up_-_DSC02850.JPG`,
> off-repo `cc0_wikimedia_chino_twill_dsc02850.jpg`, `4351×2854` sRGB 8-bit,
> SHA-256 `eca7ad1ab4f540d9efbcd2b37eeb86a705ad8b96be63ba7ed63ce3c6541cc55f`,
> `diagonal_wale` `bbox_norm [0.15, 0.15, 0.85, 0.85]`). Frozen 60-case manifest
> availability is now **43/60** (`calibration 22/30`, `held_out 21/30`; `textiles
> 7/12`, `macros 9/12`, `packshot_edge 9/12`, `portraits 10/12`, `apparel_model
> 8/12`; `17` missing slots retained without weakening material, construction,
> colour, or model-release requirements). Verified via
> `validate-corpus-manifest.py --verify-files`, **615/615** Python unit tests
> (`unittest discover`), `tests/test-web-ui.sh`, `tests/smoke-test.sh`, and
> `git diff --check`. External gates remain open: `F06` live SDXL GPU
> workflow/weights (`ComfyUI` unreachable / no SDXL checkpoints on 8 GB Apple M1
> host), remaining `17` corpus slots & paid Clarity/Krea comparator runs (`F12`),
> 30-case blind dual-reviewer ballots (`F13`), physical Android/iOS touch review
> (`F08`: `adb` and `xcrun devicectl` unavailable, no USB device attached), and
> owner creative/release signoff (`F16`).

> **F12 / MEL-63 Cooper Hewitt silk jacquard fill (2026-11-25):** Populated
> `tex_held_jacquard_brocade` (`held_out`, `textiles`) with a visually inspected,
> SHA-256-verified Public-Domain photograph from the Cooper Hewitt, Smithsonian
> Design Museum (*Fabbriche Italiane di Seterie, Como*, 1870–79,
> `CH 18766647-30`, off-repo `pd_cooperhewitt_silk_jacquard_18766647_30.jpg`,
> `3774×4096` sRGB 8-bit, SHA-256
> `2c52643ae2ca641f6d11c536b76d58ab09037be96638c03281224e5006df7090`,
> `jacquard_motif` `bbox_norm [0.16, 0.08, 0.88, 0.94]`), explicitly documented
> as jacquard-woven silk with repeating tonal floral motifs against a satin
> ground. Frozen 60-case manifest availability is now **42/60** (`calibration
> 21/30`, `held_out 21/30`; `textiles 6/12`, `macros 9/12`, `18` missing slots
> retained rather than forcing weak material/release matches). Verified via
> `validate-corpus-manifest.py --verify-files`, `615` Python unit tests
> (`unittest discover`), `tests/test-web-ui.sh`, `tests/smoke-test.sh`, and
> `git diff --check`. External gates remain open: `F06` live SDXL GPU
> workflow/weights (`ComfyUI 0.46.0` on 8 GB Apple M1 has no SDXL/ControlNet
> checkpoints), remaining `18` corpus slots & paid Clarity/Krea comparator runs
> (`F12`), 30-case blind dual-reviewer ballots (`F13`), physical Android/iOS
> touch review (`F08`), and owner creative/release signoff (`F16`).

> **Construction-fit audit continuation (2026-11-25):** The downloaded floral/
> alphabet sampler visibly uses a plain woven backing rather than the frozen
> heavyweight-fleece monogram subject. Poly Haven `wool_boucle` metadata describes
> looped knit upholstery, not the required multicolour woven tweed. Restored both
> slots to missing, preserving photographs/rights as research candidates. Current
> availability is **41/60** (calibration 21, held-out 20); fixed subjects and splits
> remain unchanged. This also means earlier benchmark outcomes cannot establish
> coverage of those missing subjects. Official material source:
> `https://api.polyhaven.com/info/wool_boucle`.

> **Fixed-subject eligibility correction (2026-11-25):** Rechecked official
> Poly Haven material metadata before promoting specialty cases. Terlenka is
> explicitly polyester, contradicting the frozen cotton-twill subject; knitted
> fleece does not establish merino/2x2 rib, and floral jacquard does not establish
> silk fiber. Restored those three fixed slots to missing; preserved candidate
> metadata and rights in `experiments/corpus_material_candidate_reviews.json`.
> Current manifest availability is **43/60**, not the earlier 46/60 assertion;
> calibration 22/30, held-out 21/30. No fixed subject or split was changed.
> Source metadata: `https://api.polyhaven.com/info/terlenka`,
> `https://api.polyhaven.com/info/knitted_fleece`,
> `https://api.polyhaven.com/info/floral_jacquard`.

> **F12 / MEL-63 CC0/Public-Domain corpus fill & held-out audition (2026-11-25):**
> Populated 16 visually inspected, SHA-256-verified CC0/Public-Domain off-repo
> photographs (Poly Haven, Wikimedia Commons, MET, Cleveland Museum of Art) with
> annotated `bbox_norm` ROIs into `experiments/corpus_manifest.json`, bringing
> frozen 60-case readiness from `30/60` to `46/60` (`calibration 23/30`,
> `held_out 23/30`: `portraits 10/12`, `apparel_model 8/12`, `textiles 9/12`,
> `macros 10/12`, `packshot_edge 9/12`). Executed a 6-case held-out `RealeSR-general-v3`
> audition (`por_held_glasses_reflection`, `por_held_high_iso_backstage`,
> `tex_held_suede_nap`, `tex_held_merino_rib`, `mac_held_care_label_symbols`,
> `pak_held_high_key_jewelry`) with `0` locked-pixel mismatches across all 6 cases
> (`4 FAIL_SHARPENING_ONLY`, `2 FAIL_SMOOTHING_REGRESSION`, off-repo receipt under
> `release-evidence/b865815/f12-heldout-6-realesr/`). Remaining 14 slots (including
> model-released portraits/apparel) and paid Clarity/Krea comparator runs remain open.

> **F05 / MEL-58 precision-base selection & manifest audition delivery (2026-11-25):**
> Added `model_id` folder/SHA-256 resolution in `RealESRGANNCNNBackend` (`fidelis/studio/hybrid_texture.py`, `fidelis/engine/restoration_runner.py`) and unified `load_audition_cases_from_manifest` (`fidelis/studio/audition.py`, `scripts/audition-melato.py`, `scripts/run-comparators.py`) supporting `corpus_manifest.json` and `melato_corpus_manifest.json` with fail-closed SHA-256 and path-traversal guards. Executed live Apple M1 NCNN comparison on `mel_028` (`3764×6688`, `0` locked pixel mismatches) across `RealeSR-general-v3`, `RealSR-DF2K`, and `ESRGAN-Remacri` (`docs/APPLE_M1_PRECISION_BASE_AUDITION.md`). `RealeSR-general-v3` (`BSD-3-Clause`) remains the selected commercial-cleared precision base (`5/8` local Melato masters `PASS_MATERIAL_DETAIL`); `RealSR-DF2K` / `ESRGAN-Remacri` commercial terms and full 60-case corpus coverage remain open.

> **Alternative-model calibration (2026-11-25):** Official SwinIR lightweight
> DIV2K x4 ran on M1 MPS and passed unchanged `mel_014` (`331×494 → 1324×1976`)
> and `mel_028` velvet (`941×1672 → 3764×6688`, `tile_core=192`, `tile_context=32`,
> `90.29 s`, `0` locked pixel mismatches, `PASS_MATERIAL_DETAIL`) calibration
> comparisons against bicubic while preserving the failing `RealeSR-general-v3`,
> `RealSR-DF2K`, and `ESRGAN-Remacri` `mel_028` comparisons; final acceptance
> remains `blocked_incomplete_evidence`. `TorchSpandrelRestorationBackend` and
> `scripts/audition-melato.py` now support bounded overlapping-context tiling and
> `auto` device selection. No model/preset promotion, held-out tuning or human
> signoff occurred. See the
> [reproduction and limits](checkpoints/2026-11-25-swinir-calibration.md).

> **Operational manifest evidence reconciliation (2026-11-24):** Read back the
> actual F05-A qualified preflight and F07 E2 live async receipt. They demonstrate
> same-grid RealeSR inference on M1 MPS, zero protected/unknown mismatches, scoped
> cancellation and restart preserving prompt identity. The manifest now records
> `live_worker_verified: true` with the receipt digest and explicit tested scope.
> F06 SDXL quality and held-out acceptance remain open; the generic operational
> declaration no longer incorrectly reports the completed worker checks as absent.

> **Replacement offline artifact (2026-11-24):** PR #115 merged as `86c4f86`.
> Rebuilt all three v3.1.0 archives on that candidate and audited contents. The
> offline archive contains only verified RealeSR-general-v3 weights, BSD notice
> and provenance; DF2K, Remacri and UltraSharp are explicitly excluded. Packages
> are retained off-repo under `release-evidence/86c4f86d/packages/`. Earlier
> `7d97abdc` offline archive is superseded and must not be distributed. Fully
> disconnected runtime/dependency installation remains a separate open gate.

> **Offline redistribution blocker (2026-11-24):** Inspection of the rebuilt
> `7d97abdc` offline archive found DF2K, Remacri and UltraSharp despite unresolved
> production terms in the catalog. Contents auditing does not cover licensing.
> A scoped packaging correction includes only explicitly cleared, exact-hash
> models and their required notices, with excluded models recorded in a receipt.
> Actual local build included RealeSR-general-v3 and excluded the three unresolved
> models. Unknown models, altered weights and missing notices are regression-tested.
> PR #114's old offline artifact must be replaced before distribution.

> **Current coordination update (2026-11-24, F12-A / MEL-79 local corpus ROI audit & F16 / MEL-68 package rebuild):** Merged PR `#113` (`7d97abd`) reclassifying `mel_028` (`509182202_1792638061047024.jpg`) from mislabeled `portraits` to `apparel_model` with visually verified `stripe_seam`, `shoe_construction`, and `velvet_interior` `bbox_norm` ROIs and annotating verified `bbox_norm` coordinates across all 8 locally verified Melato masters (`mel_010`, `mel_014`, `mel_028`, `mel_029`, `mel_038`, `mel_040`, `mel_056`, `mel_057`). Rebuilt and audited `v3.1.0` deterministic release archives (`dist/fidelis-v3.1.0.tar.gz`, `dist/fidelis-v3.1.0.zip`, `dist/fidelis-offline-bundle-v3.1.0.tar.gz`) against `7d97abdc518d5f91aa842572eb662adc9b90cc97`, stored off-repo under `release-evidence/7d97abdc/packages/`, and reconciled `config/release-candidate-v1.json` and `docs/RELEASE_READINESS.md`. Remaining open gates are strictly external hardware, off-repo corpus, paid comparator, blind human review, and owner signoff gates: `F05`/`F06` (SDXL/Clarity-style GPU texture workflow weights & quality), `F08` (physical Android/iOS touch device review — no USB devices / `adb` / `idevice_id` / `devicectl` on host), `F12-A`/`F12` (22 remaining slotted Melato masters absent from Drive, 30 open corpus slots, Clarity/Krea API runs), `F13` (30-case blind dual-reviewer ballots), and `F16` (owner creative/release signoff).

> **Current coordination update (2026-11-24, F05-A / MEL-76 live worker preflight & ComfyUI v3 COMBO support):** Shared `extract_field_choices` across `fidelis/studio/comfy.py` and `fidelis/studio/worker_preflight.py` so ComfyUI `0.46.0` v3 `["COMBO", {"options": [...]}]` specs (such as `UpscaleModelLoader.model_name`) are validated alongside legacy list specs and fail closed on missing model choices. Executed `scripts/backend-doctor.py` and `scripts/worker-preflight.py --require-qualified` live against `ComfyUI 0.46.0` (Apple M1 MPS, `127.0.0.1:8188`, `1088` nodes, `$0.00` spend, `0` secret violations), verifying `qualified_preflight` on `realesr-general-x4v3.pth` and `workflow_incompatible` on a missing upscaler. See [the F05-A live worker preflight checkpoint](checkpoints/2026-11-24-f05a-live-worker-preflight.md). Parent `F05`/`F06` (SDXL weights & visual quality), `F08` physical mobile touch, `F12`/`F13` corpus/ballots, and `F16` release packaging/signoff remain open.

> **Current coordination update (2026-11-24, F07 / MEL-61 live Studio async qualification):** Added `scripts/qualify-async-queue.py`, `fidelis/studio/async_qualification.py`, `fidelis/studio/async_scenarios.py`, `fidelis/studio/mock_comfy.py`, and `tests/test_async_queue_qualification.py` (wired into CI and `fidelis/studio/packaging.py`). Executed live `scripts/web-ui.py` + `GenerationQueue` + `ComfyTextureBackend` qualification against `ComfyUI 0.46.0` (Apple M1 MPS, `127.0.0.1:8188`, `realesr-general-x4v3.pth` same-grid workflow), passing HTTP responsiveness (`14.18 ms` max poll latency), exact protected/unknown pixel preservation (`0` mismatches), scoped cancellation without global `/interrupt`, and restart recovery preserving the exact `prompt_id` (`E2_live_async_queue_verified`). See [the F07 live async checkpoint](checkpoints/2026-11-24-f07-live-async-qualification.md). `F06` SDXL texture workflow quality, `F12`/`F13` held-out corpus/ballots, `F08` physical mobile touch, and `F16` release packaging/owner signoff remain open (`E3`/`E4` not claimed).

> **F13 audition geometry integrity (2026-11-24):** The detail-only audition
> classifier could report a passing material result despite a failing final-image
> drift screen. Both single-image and batch audition now block that pass when
> final drift is `FAIL` or protected-pixel mismatches are nonzero. Existing detail
> failures remain failures with the geometry reason added. Thresholds and fixed
> corpus criteria are unchanged. The real IMG_0932 comparison remains a failed
> diagnostic: its default central fabric ROI covers portrait/background content
> and supplies no seam/hardware evidence; it is not a qualified fabric case.

> **Clean-install startup verification (2026-11-24):** Archive for `c04aeb2`
> passed the packaging contents audit. A fresh Python 3.12 environment installed
> the documented dependencies. Web UI integration initially exceeded the old
> four-second readiness wait; the server became reachable after approximately
> thirteen seconds. With a thirty-second allowance the full HTTP integration
> suite passed. The readiness loop now detects premature server exit and bounded
> HTTP probe timeouts. This suite uses the documented fixture engine; real local
> inference evidence is recorded separately in the v1 evidence checkpoint.

> **v1 execution resumed (2026-11-24):** Reconciled candidate manifest to merged
> main `d6f420cc`; historical archive digests remain explicitly historical. Local
> ComfyUI MPS inference and automatic workflow/model hashes now have actual receipts.
> Approved Melato asset recovery, full-resolution NCNN comparison and CPU fallback
> investigation are active. See [the evidence checkpoint](checkpoints/2026-11-24-v1-independent-evidence.md).
> Creative and production approval remain pending; earlier whole-package external
> blocker statements must not prevent independent work.

> **Current coordination update (2026-11-24, F16 / MEL-68 CI test-suite completeness):** Wired the remaining unlisted repository test suites (`tests/native-inspection-ui.cjs`, `tests/test_release_readiness_gate.py`, `tests/test_adversarial_packaging_and_roi_invariants.py`, `tests/test_gate_f07_f08_adversarial.py`, `tests/test_contextdev_research.py`, `tests/test_coffee_regression.py`, `tests/test_melato_protocol.py`, and `tests/e2e/`) into `.github/workflows/ci.yml` on `work/f16-ci-test-coverage` (from `main` `78e26c7`). Verified all 605 `unittest` cases, 149 `pytest` cases (`test_coffee_regression.py`, `test_melato_protocol.py`, `tests/e2e/`), Node DOM/interaction tests, Web UI/smoke/release-pipeline/instrumentation shell suites, and Chrome CDP browser acceptance (`observed_defects: []`) pass cleanly. Confirmed remaining open items (`F05`, `F05-A`, `F06` ComfyUI SDXL, `F07` live GPU queue, `F08` physical mobile touch, `F12-A`, `F12`, `F13`, `F16`) are external hardware, off-repo corpus, paid comparator, blind human ballot, and dual-owner release signoff gates unavailable on this host. This remains an engineering integration, **not a release**, not deployment, and not visual or model-quality acceptance.

> **Current coordination update (2026-11-24, post-#104 main reconciliation):** PR #102 (`21f781f`), PR #103 (`d135326`), and PR #104 (`da2e33a`) are merged onto `main`. No open pull requests remain in `TheHighBrid/Fidelis`. All independently verifiable engineering deliverables (`F01`–`F04`, `F05-B`, `F07-A`, `F07-B`, `F08-A`, `F08-B`, `F09`, `F10`, `F11`, `F14`, `F15`, `F17`, `D01`–`D04`, Studio structural ROI proposals, and NCNN/hybrid `RestorationRunner` wiring) are merged and verified on `main`. Remaining open gates (`F05`, `F05-A`, `F06`, `F07`, `F08` physical mobile touch, `F12-A`, `F12`, `F13`, `F16`) are strictly external hardware/access/human signoffs unavailable on this Apple M1 macOS host (`ComfyUI 127.0.0.1:8188` offline/`ConnectError`, `torch_importable: false`, `nvidia_smi_present: false`, `adb not found`, full off-repo `/workspace/melato-corpus/fidelis` absent — 34 subset images locally under `~/melato-corpus/fidelis` with 8 manifest SHA-256 matches, no Clarity/Krea API keys, no blind human ballots, and no dual owner release signoff). This remains an engineering integration, **not a release**, not deployment, and not visual or model-quality acceptance.

> **Current coordination update (2026-11-24, F06 / MEL-60 NCNN & hybrid runner integration):** PR #104 (`da2e33a`) hardened `RealESRGANNCNNBackend` and `HybridTextureBackend` (`fidelis/studio/hybrid_texture.py`) to fail closed on output/base dimension mismatches (removing an implicit LANCZOS resize), wired `realesrgan_ncnn` and `hybrid` into `create_restoration_runner` (`fidelis/engine/restoration_runner.py`, with option validation satisfying Codacy limits), exposed `--backend realesrgan_ncnn|hybrid` in `scripts/audition-melato.py` and `scripts/run-comparators.py`, and added those suites to `.github/workflows/ci.yml`. Live Apple M1 `RealeSR-general-v3` smoke audition (`scripts/audition-melato.py --smoke --backend realesrgan_ncnn --detail-blend-weight 0.6 --evaluate-acceptance`) executed cleanly and reported `FAIL_SMOOTHING_REGRESSION` (`acceptance_status: blocked_incomplete_evidence`). External ComfyUI GPU SDXL workflow qualification (`F05-A`/`F06`/`F07`), 60-case corpus freeze (`F12`), blind held-out review (`F13`), physical mobile QA (`F08-B`/`F15`), and owner signoff (`F16`) remain open. This remains an engineering integration, **not a release**, not deployment, and not visual or model-quality acceptance.

> **Current coordination update (2026-11-24, F08 / MEL-59 Studio structural ROI proposal UI):** PR #103 (`d135326`) wired `POST /api/regions/jobs/<id>/propose-structure` into `/regions` Native Pixel Inspector (`fidelis/studio/studio.html`, `fidelis/studio/review-ui.js`) via **Propose structural ROIs**, **Inspect**, and explicit **Lock ROI** controls, verified by Python unit tests, Node DOM/review-UI tests, and Chrome CDP acceptance (`native_structural_propose_and_lock: true`, `observed_defects: []`). This remains an engineering integration, **not a release**, not deployment, and not physical mobile touch or model-quality acceptance.

> **Current coordination update (2026-11-24, telemetry & backlog reconciliation):** PR #102 (`21f781f`) and PR #101 (`5cf8cb1`) merged into `main`. `tests/test-pipeline-instrumentation.sh` now verifies both live local `127.0.0.1` companion telemetry ingestion and non-blocking offline fallback (`telemetry_posted=False`, `status="unreachable"`). `docs/project/backlog.json` is reconciled with `main` (`5cf8cb1`) and Linear `P-MEL-3` (`F01`–`F04`, `F05-B`, `F07-A`, `F07-B`, `F08-A`, `F08-B`, `F09`, `F11`, `F14`, `F15`, `F17`, and `D01`–`D04` marked `Done`). This remains an engineering integration, **not a release**, not deployment, and not visual or model-quality acceptance.

> **Current coordination update (2026-11-24, F10 / MEL-64 autonomous resume):** PR #101 merged bounded-stripe structural ROI candidate proposal (`propose_regions` in `fidelis/studio/structure.py`, `JobStore.propose_structure`, `POST /api/regions/jobs/<id>/propose-structure`, and `scripts/structural-roi.py propose`) into `main` at `5cf8cb1`. This remains an engineering integration, **not a release**, not deployment, and not visual or model-quality acceptance.

> **Current coordination update (2026-11-24):** The latest inspected `main` commit is `127385d` (`127385daae5f44d310e2d6d8c8bcc6f2587686a5`, committed 2026-11-23 19:58 ET) after PR #98. This remains an engineering integration, **not a release**, not deployment, and not visual or model-quality acceptance. Historical branch and test-count records below are provenance only; they must not be used as present-tense merge, CI, deployment or acceptance claims. Dated sections that still say “pending PR #12” are historical receipts; #12 is not pending. Confirm live branch/PR state before starting overlapping work.

> **Current integration checkpoint (2026-11-20):** Unified Studio PR #82 merged into `main` at `7310aa6`. This is an engineering integration, **not a release**, not deployment, or visual/model-quality acceptance. Start new work from the latest `main`; open PRs remain independent review work. Historical snapshots and branch-specific evidence below are retained for provenance and must not be interpreted as current branch instructions.

Snapshot date: 2026-11-10. Latest delivery base: `e0a8602`; native-inspection delivery is the commit containing its receipt below. Original Studio snapshot: `5f32fba`.
The 2026-11-10 date applies to those historical receipts, not to the coordination banner above. This page is a committed checkpoint, not a live status feed.

## Live main as of 2026-11-24

Latest inspected `main` is `127385daae5f44d310e2d6d8c8bcc6f2587686a5`. First-parent history after the #82 Studio merge (`7310aa6`, 2026-11-20) includes:

- F16 release-declaration guards: #88 fail-closed offline manifest preflight, #89 hardened quality digest and explicit dual-owner release signoff, #90 fail-closed on truthy non-boolean declarations. These are engineering checks, not a completed owner signoff.
- Protected-export and structure integrity: #83 transparency/orientation/colour metadata, #85 animated PNG import rejection, #86 source-grid and stripe-screening validation, #92 RGB16 IHDR fail-closed.
- F06 ComfyUI protocol fail-closed work: #93 boolean output indices, #94 linked output-index validation, #95 malformed prompt acknowledgement reconciliation, #96 malformed reconciliation payloads.
- Docs: #84 contributor entrypoints, #91 blueprint/roadmap reconciliation.
- #98 isolated Context.dev research capture (issue #97).

PR #12 merged via unified PR #82. Product-edge work from PR #14 landed through #64 and #82; #14 itself was closed unmerged. Do not treat #12 or #14 as pending merges.

Latest `main` push CI on `127385d`: Fidelis CI run [45301452853](https://github.com/TheHighBrid/Fidelis/actions/runs/45301452853) success (`shell-and-sweep-tests` on ubuntu-latest and macos-latest) and report-integrity run [45301453130](https://github.com/TheHighBrid/Fidelis/actions/runs/45301453130) success. That is fixture CI, not visual, GPU, device, or release acceptance. Codacy did not run on that `main` push.

### Open pull requests (tree/diff audit vs `127385d`, 2026-11-24)

Do not merge these leftover PRs as if the work were missing from `main`. Several are dirty or still targeted at obsolete bases. Close or retarget only with owner approval.

| PR | Verdict | Notes |
| --- | --- | --- |
| #75 | Fully absorbed, safe to close | Head `9c53598` is an ancestor of `main` (ahead 0, 282 behind). |
| #66 | Fully absorbed, safe to close | Head `ec4adc5` is an ancestor of `main` (ahead 0, 184 behind). |
| #67 | Fully absorbed, safe to close | Head `36bd4e6` is an ancestor of `main` (ahead 0, 126 behind). |
| #81 | Fully absorbed, safe to close | Four unique commit SHAs remain, but file diffs vs `main` show no unabsorbed logic. `scripts/verify-protected-export.py` is a strict subset of `main`; CI and export tests on `main` already cover the intended guards. The tip is 287 commits behind. |
| #58 | Has unique changes; do not merge as-is | Only leftover vs `main` is executable mode `100755` on `scripts/check-studio-integration.py` (`main` is `100644` with identical later, stricter script content). Merging the PR would regress that script. |
| #87 | Has unique changes; do not merge the dirty PR | Unique leftovers: (1) `.github/workflows/ci.yml` explicitly runs `test_studio_png_single_frame.py`, `test_structure_screen_contract.py`, and `test_current_main_handoff.py`, which exist on `main` but are absent from the curated workflow list; (2) the same executable-mode bit as #58. Other file diffs are stale or equivalent wording already superseded on `main` (#83–#86, #92, later STATUS banner). The PR is conflicted against current `main`. |

The #58/#87 executable-mode leftover and the three unlisted CI test modules are housekeeping items, not release gates, and are not claimed fixed here.

Leftover open-PR Codacy conclusions were not certified resolved on `main`: #66 tip `ec4adc5` action_required (12 new issues), #67 tip `36bd4e6` (10 new), #75 (1 new), #87 (1 new), #58 (1 new). #81's head was Codacy success. Codacy did not run on the `127385d` `main` push.

### Release gates still open

None of the following is accepted or certified by current `main` CI:

- E2: live ComfyUI GPU texture worker qualification (F05-A / F06 / F07), including live queue/cancellation against a real worker.
- F12 / F12-A: rights-cleared 60-case photographic corpus is not frozen. The 2026-11-19 unified checkpoint records 30/60 off-repo Melato slots inventoried, still pending `--master-root` byte verification and license clearance, with 30 slots still unfilled. Paid comparator runs are not done.
- F13: 30-case dual-reviewer blind held-out human signoff is not done.
- F08-B / F15: physical Android/iOS touch-device review is not done. Headless Chrome is not device signoff.
- F16: owner release signoff is not done. `main` has the dual-owner declaration guards from #88–#90; those guards are not themselves a signoff.
- Automatic segmentation / confidence-mask quality is not qualified; F09 remains partial.
- Automatic structural-detail detection and production-corpus validation remain open (bounded-stripe luminance-edge cluster proposal `scripts/structural-roi.py propose` / `POST /api/regions/jobs/<id>/propose-structure` is now implemented as a read-only contrast heuristic requiring explicit operator lock; semantic OCR/hardware recognition and 60-case corpus validation remain open).
- Managed ICC / alpha / precision export and target-device colour acceptance remain open.
- External hardware/access gates confirmed unavailable on the audited Apple M1 (`8 GB`) macOS host (`2026-11-24`): no reachable ComfyUI worker (`127.0.0.1:8188` `ConnectError`), no PyTorch (`torch_importable: false`), no NVIDIA GPU (`nvidia_smi_present: false`), no physical Android/iOS touch device (`adb not found`), no local off-repo 60-case Melato masters (stored off-repo on `/workspace/melato-corpus/fidelis`; only 34 subset/pool images are present locally under `~/melato-corpus/fidelis`), and no paid Clarity/Krea API budget/keys.

## Delivery reality

| Record | Verified state |
| --- | --- |
| Audited baseline code on main | Historical audit `0f10ca6`. Pre-Studio `main` at integration time was `1c954cd`. Studio landed via PR #82 at `7310aa6`. Latest inspected `main` is `127385d`. |
| Studio code | PR #12 and the product-edge work from PR #14 are on `main` through #64 and #82. This is not a release. Historical source heads were not rewritten. |
| Project coordination | Linear Fidelis Studio, P-MEL-3; existing umbrella MEL-53 linked to GH #11 |
| Product status | Engineering alpha; no GPU quality certificate or parity claim |
| Latest runtime work | D01-D04, F07-A and F08-A are on `main` via #82. Later integrity, F06, and F16 declaration guards are also on `main`. External acceptance gates remain open. |

## Implemented achievements

- F01-F04: corrected plan, tested linear-light compositor and CLI, exact protected
  pixels, persistent jobs/artifacts/revisions, storage limits and restart recovery.
- F05/F06: runtime/checksum inventory, exported-graph validation, local ComfyUI
  transport and CLI/job texture replacement with preserved masks.
- F07 groundwork: run/prompt identity, timeout resume, cache verification and
  uncertain-submission reconciliation without automatic duplicate generation.
- F08: optional imported masks, protect/skin/hair/fabric painting, erase,
  size/hardness/opacity, unsaved undo/redo, keyboard controls, preview zoom,
  revision reload, comparison and streaming full-resolution PNG export.

F01-F04 implementation is on `main` via #82; Linear workflow labels may lag.
F05-F08 remain partial; the existence of these modules is not the final
one-click, automatically segmented, GPU-accepted product.

## Verification provenance

At the recorded Studio SHA, 62 local Python tests passed, plus existing web UI HTTP
integration, static smoke checks and JavaScript syntax. Coverage includes native/
browser brush math parity, persistence, revision/concurrency/rollback, malformed
uploads, Comfy HTTP protocol states and CLI cache reuse. The Comfy fixture deliberately
uses fixed pixels and a FixtureTexture node; it is not GPU inference evidence.
Remote CI, visual appearance and target-device evidence must be checked separately.
Historical checkpoint counts do not replace the latest delivery evidence below; none certifies model quality.

## What remains

Actual selected model/workflow output and compatibility; live qualification of async execution/cancellation; browser/device acceptance;
automatic confidence masks; logo/seam/hardware detection and internal drift checks;
managed ICC/alpha/precision export; rights-cleared corpus and Clarity/Krea held-out
comparisons; resumable Studio batches; production packaging and release signoff.

See [Roadmap](ROADMAP.md) for F01-F17 and [Risks](RISKS.md) for inherited defects.
The original detailed [task ledger](../FIDELIS_STUDIO_TASKS.md) remains a supporting
implementation checkpoint; this page is the concise takeover entry point.

## Current capability boundary

The audited development executor had no native candidate/runtime, PyTorch,
NVIDIA tooling, reachable ComfyUI worker or configured cloud keys. That is not a
claim about the owner's Mac/tablet or proof that every future executor lacks a GPU.
Previous browser review could not reach the local server; visual/device acceptance
is still open. Do not repeat the same failed connection or model experiment without
a material change in setup/evidence.

## Next work and checkpoint

Documentation/management setup is published. D01-D04 now have a regression-tested
implementation in the Studio branch. No new model or paid inference was started.
Contributors can independently prepare corpus/weight provenance and implement
scoped async work and native crop inspection. A real compatible worker/model is required
before F05/F06 live quality acceptance. Complete a checkpoint receipt for the next
actual code or quality change and update its existing Linear issue.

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

## Studio structural controls · 2026-11-13

The native inspector can check the displayed crop for pixel and strong-edge changes and commit a rectangular lock. It reloads the crop on the new revision. See [Studio crop locks](../STRUCTURAL_ROIS.md#lock-a-crop-in-studio).

## Master export and batch delivery · 2026-11-13

The [export checkpoint](checkpoints/2026-11-13-export-and-review.md) covers
RGB16/alpha CLI reblending, saved batch export and the PR review fixes.
F11 and F14 remain in progress for browser and live-worker acceptance.

Studio now also offers a 16-bit download from a saved revision. It recomputes
the linear-light blend directly from the stored passes and masks in bounded
stripes. See [master export](../STUDIO_EXPORT.md). Managed browser ingest and
target-device colour acceptance remain open.

## Saved batch precision and recovery · 2026-11-13

F14 / MEL-67 accepts per-item 8-bit or 16-bit PNG export from saved Studio
revisions. The resume receipt binds the requested bit depth and accepts older
8-bit receipts. Output budgets include interrupted staging and temporary
verification copies. Model-backed batch scheduling remains open.
See [master export](../STUDIO_EXPORT.md).

Verification: 144 Python tests, web HTTP integration and smoke tests passed.
A CLI replay from a persisted job created and reused a 16-bit PNG. Independent
review reproduced a temporary master mapping overlap and identified receipt
staging ahead of its byte check. Both now have regression coverage.

## Unified M1–M4 implementation, PR #12 hardening & Apple M1 audition · 2026-11-13

All M1–M4 engineering deliverables (`F05-A`, `F05-B`, `F08-B`, `F10`, `F11`, `F12`, `F13`, `F14`, `F15`, `F16`) are now unified on `feat/region-aware-studio` alongside `F09` (`SegFormer B0` smoke test) and `F10` (`fidelis/studio/structure.py` + Studio crop check/lock controls). **189 Python unit tests pass**, plus `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-release-pipeline.sh`, and `tests/test-browser-acceptance.sh` (`Google Chrome 157.0.8103.79` CDP on `darwin arm64` with `observed_defects: []`).

Target-device **Apple M1 (8 GB RAM) Vulkan NCNN precision-base audition** (`F05` / `MEL-58`) is recorded in [`docs/APPLE_M1_PRECISION_BASE_AUDITION.md`](../APPLE_M1_PRECISION_BASE_AUDITION.md) across `RealeSR-general-v3` (`70.9–104.6 MB` peak RSS, `1.35–1.80 s` on `512×512 -> 2048×2048`), `RealSR-DF2K` (`556.8–684.1 MB` peak RSS, `PSNR 34.70–37.41 dB`), and `ESRGAN-Remacri` (`407.7–415.1 MB` peak RSS, `98.93%–99.22%` gradient coherence) with `0.0 px` registration shift across all evaluated blocks and ROIs. Target-device **Apple M1 (8 GB RAM) SegFormer B0 segmentation benchmark** (`F09` / `MEL-62`, `onnxruntime 1.32.0`) is recorded in [`docs/SEGFORMER_B0_AUDITION.md`](../SEGFORMER_B0_AUDITION.md) (`0.44–0.83 s` total CLI + stripe upsample latency and `292.1–379.0 MB` peak RSS across `512×512` to `2048×2048` grids). An **end-to-end 4.2 MP (`2048×2048`) Apple M1 multi-pass Studio pipeline replay** (`RealeSR-general-v3` base + `ESRGAN-Remacri` texture pass + `SegFormer B0` proposal/accept + `F10` 4x patch/zipper locks preserving all `103,376` locked pixels bit-for-bit + `F11`/`F14` 16-bit/8-bit batch export + `F15` workspace snapshot/restore + `F16` release candidate manifest `config/release-candidate-v1.json`) is recorded in [`docs/APPLE_M1_PRECISION_BASE_AUDITION.md`](../APPLE_M1_PRECISION_BASE_AUDITION.md#6-end-to-end-42-mp-2048--2048-multi-pass-studio-pipeline-benchmark-on-apple-m1-8-gb) and [`docs/RELEASE_READINESS.md`](../RELEASE_READINESS.md).

Remaining gates are strictly external `E2..E4` operational/human gates: live ComfyUI GPU texture worker (`F05-A`/`F06`/`F07`), 60-case licensed photographic corpus & paid comparator runs (`F12-A`/`F12`), 30-case blind human signoff (`F13`), physical Android/iOS touch hardware review (`F08-B`/`F15`), and owner release signoff (`F16`). PR #12 later landed on `main` via #82; it is not a remaining merge gate.

## F07-B generation cache budget · 2026-11-16

On the isolated MEL-82 branch, the local Comfy PNG cache now has an explicit
2048 MiB default payload cap, bounded atomic staging and same-run recovery after
quota rejection. Existing cached outputs and run identities are retained.
See [the checkpoint](checkpoints/2026-11-16-generation-cache-budget.md).
Operator-managed retention, complete filesystem/RSS measurement and live F07
acceptance remain open. This is a scoped change awaiting review, not a release.

## PR #12 review-remediation checkpoint · 2026-11-15

The Studio branch now includes five independently regression-tested corrections to the 2026-11-14 Codex review of PR #12: mandatory F13 comparator coverage (#17), fail-closed unknown-region fidelity (#18), separate audition image artifacts (#19), truthful Comfy weight/workflow provenance (#20), and actual generation SQLite backup schemas (#21). All five changes were merged into `feat/region-aware-studio` as squash commits; combined branch head after this delivery is `929334bed65de8db54e4a1bc6732f7176a91c5e6`. Each PR passed its Linux/macOS matrix and latest code review; focused integrated local tests passed **33 tests plus 4 subtests**. On 2026-11-15, the branch-head CI run [43673811216](https://github.com/TheHighBrid/Fidelis/actions/runs/43673811216) was independently checked through GitHub's run API and reported `completed` with conclusion `success` for that exact head SHA. This verifies the combined CI run; it does not merge, deploy, release or satisfy the remaining operational/human acceptance gates.

See [review remediation checkpoint](checkpoints/2026-11-15-pr12-review-remediation.md) for precise PR links, evidence scope and residual issues. The Docker Compose bridge-to-loopback transport defect remains open pending a security-preserving deployment test. No production promotion, paid comparator, live Comfy GPU acceptance or physical Android/iOS touch acceptance is claimed by these corrections.

## MEL-77 queue reliability handoff · 2026-11-19

Owner approved this run. Base is `f120f222f3b62890d17d760eb21a32294440fc0d` on `work/mel-77-registration-recovery-20261118` (draft PR #57). Delivery branch: `work/mel-77-ci-queue-bot03-20261119`. The commit that adds this note is the branch head. This is fixture/protocol evidence, not live GPU verification, merge, or release.

Claimed files:

- `fidelis/studio/generation.py`
- `tests/test_generation_queue.py`
- `fidelis/studio/packaging.py` (required archive path for `fidelis/studio/cancellation.py` only)
- `docs/ASYNC_GENERATION.md`
- `docs/project/STATUS.md`

`CancellationHandle` stays frozen. CI failure `test_retired_token_uses_durable_cancellation_before_result_apply` was reproduced locally on Python 3.12.3 as `dataclasses.FrozenInstanceError: cannot assign to field 'is_requested'` and then `cannot delete field 'is_requested'` from `patch.object(handle, 'is_requested', ...)`. The test now injects `PermissionError` through `CancellationSignals` and still requires a durable cancel to block an applicable receipt. A retired token with no durable flag does not cancel or block apply.

Queue hardening in the same module: SQLite writes use `BEGIN IMMEDIATE` and `synchronous=FULL`; a raised transaction does not publish the partial row; an empty, truncated, or non-SQLite `queue.sqlite3` raises `QueueStorageError` and is not rewritten; a readable database with a damaged task row is quarantined as `needs_review` (`quarantined`, `CorruptRecord`, SHA-256 of the rejected bytes) and is not executed or resumed until an explicit cancel; process restart marks valid `running`/`applying` rows `interrupted` and still runs untouched `queued` work; one in-flight claim and one worker thread are enforced; an unexpected worker exception marks the in-flight row `interrupted` and later tasks still run. No new ADR: the task table and single-owner boundary are unchanged.

Deliberately left out: `scripts/install-macos-runtime.sh` still downloads the native NCNN runtime and is not called by `scripts/package-offline-bundle.sh`; no WAL migration; no cross-database exactly-once apply reconciliation; no generated-cache quota; no edits to the region-aware studio UI or the codex product edge; no live Comfy worker run.

Local checks on this workspace, final tree:

- `unittest discover -s tests -p 'test_*.py'` without pytest: 314 results, 5 errors, all `tests/e2e/test_tier{1,2,3,4,5}_*.py` failing to import pytest. Those modules are pre-existing and are not in the CI per-file unittest steps. The other tests passed.
- Same discover after pytest was installed so those modules can import: **309 tests, OK, 71.646s**. Unittest does not execute the pytest functions.
- `tests/test-web-ui.sh`: `Web UI server tests passed.`
- `tests/smoke-test.sh`: `Static smoke tests passed.`
- `git diff --check`: clean.

GitHub Actions run [44510346371](https://github.com/TheHighBrid/Fidelis/actions/runs/44510346371) on `650e87442e764214c796195fb12366f1c6f636b7` completed with conclusion `success`. Both `shell-and-sweep-tests` jobs succeeded, and **Durable background generation and cancellation tests** succeeded on Ubuntu (10:57:54Z–10:58:21Z) and macOS (11:00:31Z–11:01:39Z). Codacy Static Code Analysis on that same SHA completed `action_required` (“3 new issues”). Live cancellation against a real ComfyUI worker remains a separate gate.

This branch then merges Bot01 tip `b03100192544024f56646c91ee560b8857de7e1c` (`origin/cursor/integrate-pr12-pr14-7a85`) with merge commit `15423b9f3ea9ba2b3ae28104dca64f6ce231ac51`. PR #12/#14 integration notes below stay. Queue behavior stays the MEL-77 record above.

Codacy on `650e874` reported three new medium issues in `fidelis/studio/generation.py`: two `type()` integer checks (lines 212 and 240) and one `try/except/pass` (line 557). The revision check now uses `isinstance` and still rejects booleans. A failed abandon write is recorded and retried instead of discarded. Local checks after that edit and the merge: `unittest discover` **371 tests, OK, 75.676s**; `tests/test-web-ui.sh` and `tests/smoke-test.sh` passed; `git diff --check` was clean. Remote CI and a cleared Codacy check for the new tip are separate evidence.

## F08-B browser gate integrity follow-up · 2026-11-16

The bounded MEL-80 follow-up makes acceptance reports and exit codes agree, verifies
the actual expected stale-save conflict, and bounds browser command failures. Eight
Node regression tests pass; Linux Chromium aborted before DevTools startup, so this
does not renew the historical macOS browser acceptance. See the
[gate integrity receipt](checkpoints/2026-11-16-browser-gate-integrity.md).

## PR #12 security and maintainability remediation · 2026-11-17

The scoped browser security follow-up [PR #38](https://github.com/TheHighBrid/Fidelis/pull/38)
passed Codacy and both GitHub workflows before integration into the Studio feature
branch, not `main`. The runner now publishes artifacts using descriptor-relative
atomic writes and transmits browser-derived values as CDP arguments instead of
interpolating executable expressions. Provenance, comparator execution, blind review,
held-out acceptance, and release readiness were decomposed into independently
testable stages without relaxing their evidence requirements. No live-worker,
physical-device, human visual, or release acceptance is implied by these changes.

## F10 / PR #14 product upscale review remediation · 2026-11-17

The opt-in product command now feathers inward from the union of permitted
texture ROIs while preserving every unknown and locked base pixel. It creates
missing output parent directories before staging, and rejects wrong-sized model
outputs without replacing a prior export. The inherited browser runner now
handles execution failures explicitly while retaining cleanup and a nonzero exit.
These changes are fixture/protocol evidence on the PR #14 branch, not photographic
acceptance or release. See [ROI protection](../ROI_DRIFT_SCREENING.md).

## Integration onto main · 2026-11-19

This branch starts at main `1c954cd5d3b949c124b467228669213a50d47355` and merges
PR #12 (`26d80750`) and then PR #14 (`62f55cb`). It does not merge those pull
requests, rewrite their heads, or claim visual, GPU, or release acceptance.

Conflict resolution, where the two histories disagreed:

- `.github/workflows/ci.yml`: both sides. Main's upload and interaction jobs stay, and the Studio suite stays, including the product-upscale job from PR #14. The main provenance, tiling, protected-export, Compose exposure, and color-routing tests are now explicit CI jobs.
- `fidelis/core/pipeline.py`: main's provenance module and hyphenated tiled entrypoint. PR #12's nullable metrics stay, and the selected CLI is passed to tiled upscale. PR #14's `run_native_pass` stays. A gradient value is not labelled LPIPS.
- `fidelis/eval/corpus.py`: main's aligned 4× synthetic pairs.
- `scripts/web-ui.py`: main's 32 MiB upload gate, image decode, and 16-megapixel limit, plus the regional routes. The server still defaults to `127.0.0.1`.

The unsigned sidecar keeps main's MEL-73 writer. Its media type is
`application/vnd.fidelis.provenance+json`. A successful write is `unsigned`; a
failed write is `write_failed`. The record also carries
`record_type: unsigned_execution_record` and `signature_info.signed: false`.
The 2026-11-10 pipeline-integrity receipt describes the earlier PR #12 writer,
including `application/json`. That receipt is not the current sidecar contract.
Nothing here is a verified C2PA manifest.

Local verification on this branch, Python 3.12 with the documented test
dependencies plus pytest so `tests/e2e` can import:

- `unittest discover -s tests -p 'test_*.py'`: 312 tests, OK. Without pytest the
  same command reported 5 e2e import errors. Discovery does not execute the
  pytest functions.
- `tests/test-web-ui.sh` and `tests/smoke-test.sh` passed.
- `node --check` passed for `fidelis/studio/editor.js`,
  `fidelis/studio/inspection.js`, `scripts/browser-acceptance.mjs`,
  `tests/native-inspection-ui.cjs`, and
  `tests/test_browser_acceptance_report.mjs`.
- `node --test` passed for `tests/test-studio-interactions.cjs` and
  `tests/test_browser_acceptance_report.mjs`. The native inspection fixture is
  executed by `tests/test_native_inspection.py`, which is inside the 312.
- `git diff --check` is recorded with the commit. No GPU, visual, or device
  acceptance is claimed. Remote CI is separate evidence.

The first macOS CI job failed in `test_oversized_request_rejected_before_read`
with `ConnectionResetError` while reading the 413 response. The handler now
sends that JSON error with `Content-Length` and discards at most 64 KiB of
bytes already buffered, so the socket can close. It still does not read the
declared oversized body. Local discovery after that change remained 312 tests,
OK. Ubuntu CI and the browser-report job had passed on the previous head.
Codacy on this draft is a separate finding and is not cleared here.

## Studio review UI polish · 2026-11-19

On `work/bot06-studio-ui-krea-polish-20261119`, based on `26d80750`, the regional
page now has display-only per-channel mask visibility, overlay strength, a
protection hatch, a docked or pinned native inspector, arrow-key crop nudging,
and a browser-decoded crop RGB readout. Preview zoom stays labelled as the
reduced overview. Blend saving and protection semantics are unchanged.

Local discovery passed **263 tests in 59.962s** after the executor's missing
`pytest` import was installed. The same command had first reported 268 tests and
5 E2E import errors. Web UI integration, static smoke, `git diff --check` and
the touched JavaScript syntax checks passed. Headless Chrome 157.0.8103.50 on
this Linux host exercised a synthetic 64×48 pair at 1440, 900 and 390px. A
follow-up on the same branch places the canvas and mask legend before the import
form at widths through 780px. The repeated headless check kept 390px in stack
order (canvas, then legend, then import) and kept 900px and 1440px as a left
rail plus canvas, with no horizontal overflow at those three widths. That is
not physical-device or human visual acceptance. See
[the receipt](checkpoints/2026-11-19-studio-ui-krea-polish.md).

## Unified Studio & PR stack reconciliation · 2026-11-19

On `work/unified-studio-20261119`, stacked cleanly onto `PR #64` (`b031001`), all
open M1–M4 engineering PRs (`#48`, `#61`/`#75`, `#65`, `#66`, `#67`, `#69`–`#73`,
`#76`, `#77`, `#78`, `#79`, `#80`, `#81`) are reconciled additively with
updated `REQUIRED_ARCHIVE_PATHS` and CI coverage. Local verification passes
**498 Python unit tests**, **140 E2E pytest scenarios**, `tests/smoke-test.sh`,
`tests/test-web-ui.sh`, `tests/test-release-pipeline.sh`,
`tests/test-browser-acceptance.sh` (Chrome 157.0.8103.79 CDP, `0` defects),
Node UI/interaction tests, `scripts/audit-model-provenance.py`, and zero-cost
`E2` `RealeSR-general-v3` M1 execution (`scripts/qualify-realesr-general-v3.py --record-live`).
See the [2026-11-19 unified integration checkpoint](checkpoints/2026-11-19-unified-studio-integration.md).
Remaining external gates: live GPU ComfyUI worker, off-repo 60-case licensed
corpus completion & dual-reviewer human signoff, physical touch-device QA, `main`
merge, and owner release signoff.
