# Audition streaming PNG export, deferred bicubic reference & PR #159/#160 landing · 2026-12-01

Parent task: `F13` / `MEL-66`.  
Base commit: `e8e4308` (`origin/main`, after PR #159 `e86641c` and PR #160 `e8e4308`).  
Branch: `work/resume-20261201`.

## 1. PR #159 and PR #160 unblocking & landing

- **PR #159 (`e86641c`, `work/f13-bounded-audition-report`)**: Extracted `_render_case_crops` in `fidelis/studio/audition.py` so `_render_case_section` satisfies Codacy's 50-line function limit. Verified `693/693` unit tests, `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `Codacy Static Code Analysis`, `Browser acceptance report integrity`, and `Fidelis CI` (`ubuntu-latest` + `macos-latest`), then squash-merged into `main` (`e86641c`).
- **PR #160 (`e8e4308`, `work/f13-bounded-texture-metrics`)**: Rebased onto `origin/main` (`4cab7b5`), resolved the `docs/project/STATUS.md` conflict preserving both `#158` and `#160` checkpoints, verified `tests.test_detail_metrics` + `tests.test_tiler` + `tests.test_hybrid_texture` (`28/28`) plus full GitHub `Fidelis CI` (`ubuntu-latest` + `macos-latest`) and `Codacy Static Code Analysis`, then squash-merged into `main` (`e8e4308`). Verified Linear `MEL-66` (`F13`) remains `In Progress`.

## 2. Audition streaming full-frame PNGs & deferred bicubic allocation

- Added `_write_rgb_png_file` in `fidelis/studio/audition.py` using `fidelis.studio.png.write_rgb_png` so `_run_single_case_audition` and `run_model_vs_bicubic_audition` stream `source_1x.png`, `candidate_4x.png`, and `bicubic_4x.png` scanline-by-scanline without allocating transient full-frame Pillow copies.
- Deferred `bicubic_rgb = _bicubic_upscale(...)` in `_run_single_case_audition` and `run_model_vs_bicubic_audition` until after `RestorationRunner.run(...)` completes so the audition harness's `bicubic_rgb` does not sit resident alongside `base_4x`, `raw_candidate`, and `guarded` during inference and region composition.
- Added `test_audition_streams_full_frame_pngs_and_defers_bicubic_reference` in `tests/test_model_audition.py` verifying execution order (`runner` before `_bicubic_upscale`) and `inspect_cached_generated_png(..., verify_crc=True)` integrity.

## 3. Verification on `work/resume-20261201` (after all code edits)

- `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q`: **`698/698` passed** (`253.429 s`).
- `.venv/bin/pytest tests/test_coffee_regression.py tests/test_melato_protocol.py tests/e2e/ -q`: **`149/149` passed** (`86.34 s`).
- `tests/smoke-test.sh`, `tests/test-web-ui.sh`, `tests/test-audition-report.sh`, `tests/test-batch-audition.sh`, `tests/test-release-pipeline.sh`: **all passed**.
- `node --check fidelis/studio/editor.js` and `git diff --check`: **clean**.
- `/usr/bin/time -l` `23.04 MP` (`1200×1200 → 4800×4800`) end-to-end `run_model_vs_bicubic_audition` probe (`bicubic` runner, `generate_html=True`): `verdict: PASS_MATERIAL_DETAIL`, `candidate_4x.png` `68,503,310` B & `bicubic_4x.png` `68,503,310` B (`iend_complete: True`, CRC-verified), `audition_report.html` `8,053` B, `813,531,136` B (~`775.8 MiB`) max RSS, `2,063,730,968` B (~`1.92 GiB`) peak memory footprint, `0` swaps.

## 4. Known limits and next concrete action

- Host capabilities on this Apple M1 (`8 GB` RAM, `~11 GiB` free on `/`) remain without `nvidia_smi`, without reachable `127.0.0.1:8188` ComfyUI/SDXL checkpoints, and without `adb`/`idevice_id`. `tex_charmeuse_satin` (`5588×7231 → 22352×28924`, `646.5 MP`, `~1.94 GB` per RGB uint8 array) remains infeasible on 8 GB RAM / 11 GiB disk without streaming `base_4x`/`raw_candidate` on disk.
- External `E2..E4` gates remain open: `#134` split/slot reconciliation, missing `mel_032` + `14/60` corpus slots, live SDXL ComfyUI GPU worker & commercial license clearance (`F05`/`F06`/`F07`), paid Clarity/Krea comparators (`F12`), physical Android/iOS touch QA (`F08`/`F15`), 30-case blind dual-reviewer ballots (`F13`), and dual-owner release signoff (`F16`).
- Next concrete action: review/merge the `work/resume-20261201` PR, then resolve the owner/external `#134` corpus split/slot + missing `mel_032` gate or provision a live SDXL GPU worker (`F06`) and physical mobile test devices (`F08-B`).
