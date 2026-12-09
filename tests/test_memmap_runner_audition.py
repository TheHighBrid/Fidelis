"""Parity and bounded-memory tests for memmap-backed runner, checkpoints, and audition."""

from __future__ import annotations

import gc
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

from fidelis.engine import checkpoints, restoration_runner, tiler
from fidelis.engine.checkpoints import _write_npy_atomic, make_raw_checkpoint_callback
from fidelis.engine.restoration_runner import RestorationRunner, _bicubic_upscale
from fidelis.engine.tiler import MultiDiffusionTiler
from fidelis.postprocess import regions
from fidelis.studio.audition import run_model_vs_bicubic_audition


class _DeterministicTextureBackend:
    model_id = "det_tex_test"
    backend_name = "deterministic_test"
    weights_sha256 = "0" * 64

    def restore(self, source_rgb, *, base_4x, scale, target_shape, case_id=None):
        del source_rgb, scale, case_id
        out = regions.alloc_array_buffer(target_shape, np.uint8, memmap_threshold=1)
        h = target_shape[0]
        for y0 in range(0, h, 16):
            y1 = min(h, y0 + 16)
            out[y0:y1] = np.clip(base_4x[y0:y1].astype(np.int16) + 7, 0, 255).astype(np.uint8)
        return out, {"test": True}


class MemmapRunnerAndAuditionTests(unittest.TestCase):
    def test_alloc_array_buffer_and_copy_strips_lifecycle(self) -> None:
        small = regions.alloc_array_buffer((8, 8, 3), np.uint8, memmap_threshold=100)
        self.assertIs(type(small), np.ndarray)

        mm = regions.alloc_array_buffer((16, 12, 3), np.uint8, memmap_threshold=100)
        self.assertIsInstance(mm, np.memmap)
        mm[:] = 123
        sub = mm[4:8]
        del mm
        gc.collect()
        self.assertEqual(int(sub[0, 0, 0]), 123)

        copied = regions.copy_array_strips(sub, memmap_threshold=10, strip_rows=2)
        self.assertIsInstance(copied, np.memmap)
        np.testing.assert_array_equal(copied, sub)

    def test_bicubic_upscale_memmap_strip_matches_in_memory_bit_for_bit(self) -> None:
        rng = np.random.default_rng(2026)
        src = rng.integers(0, 256, (67, 53, 3), dtype=np.uint8)
        for tw, th in ((53 * 4, 67 * 4), (171, 211)):
            with self.subTest(tw=tw, th=th):
                expected = _bicubic_upscale(src, tw, th, memmap_threshold=10_000_000)
                actual = _bicubic_upscale(src, tw, th, memmap_threshold=1)
                self.assertIsInstance(actual, np.memmap)
                np.testing.assert_array_equal(actual, expected)

    def test_tiler_and_compose_memmap_out_match_in_memory_bit_for_bit(self) -> None:
        rng = np.random.default_rng(17)
        src = rng.integers(0, 256, (18, 22, 3), dtype=np.uint8)
        t = MultiDiffusionTiler(tile_size=24, overlap=8, scale=2, weight_type="cosine")

        def _tile_fn(tile):
            return np.repeat(np.repeat(tile, 2, axis=0), 2, axis=1)

        ref_tiler = t.process(src, _tile_fn)
        out_buf = regions.alloc_array_buffer((36, 44, 3), np.uint8, memmap_threshold=1)
        mm_tiler = t.process(src, _tile_fn, out=out_buf)
        self.assertIs(mm_tiler, out_buf)
        np.testing.assert_array_equal(mm_tiler, ref_tiler)

        base = rng.integers(0, 256, (36, 44, 3), dtype=np.uint8)
        tex = rng.integers(0, 256, (36, 44, 3), dtype=np.uint8)
        conf = np.ones((36, 44), dtype=np.float32)
        fab = np.ones((36, 44), dtype=np.float32)
        ref_comp, ref_alpha = regions.compose_regions(base, tex, fabric=fab, confidence=conf)

        with patch.object(regions, "_MEMMAP_PIXEL_THRESHOLD", 1), patch.object(regions, "_COMPOSE_STRIP_ROWS", 7):
            mm_comp, mm_alpha = regions.compose_regions(base, tex, fabric=fab, confidence=conf)
        self.assertIsInstance(mm_comp, np.memmap)
        self.assertIsInstance(mm_alpha, np.memmap)
        np.testing.assert_array_equal(mm_comp, ref_comp)
        np.testing.assert_array_equal(mm_alpha, ref_alpha)

    def test_write_npy_atomic_streams_memmap_identically_to_np_save(self) -> None:
        rng = np.random.default_rng(91)
        arr = rng.integers(0, 256, (70, 50, 3), dtype=np.uint8)
        mm = regions.copy_array_strips(arr, memmap_threshold=1, strip_rows=16)
        self.assertIsInstance(mm, np.memmap)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p_stream = root / "stream.npy"
            p_ref = root / "ref.npy"
            meta = _write_npy_atomic(p_stream, mm)
            np.save(p_ref, arr, allow_pickle=False)
            self.assertEqual(p_stream.read_bytes(), p_ref.read_bytes())
            self.assertEqual(meta["pixel_sha256"], checkpoints.compute_rgb_pixel_sha256(arr))

    def test_memmap_runner_and_audition_match_in_memory_bit_for_bit(self) -> None:
        rng = np.random.default_rng(303)
        src = rng.integers(0, 256, (32, 32, 3), dtype=np.uint8)
        rois = [
            {"id": "fab", "kind": "fabric", "policy": "texture_allowed", "rect": [16, 16, 80, 80]},
            {"id": "zip", "kind": "seam", "policy": "preserve", "rect": [0, 0, 16, 16]},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src_path = root / "src.png"
            Image.fromarray(src).save(src_path, format="PNG")
            case = {"id": "mm_case", "source_path": str(src_path), "split": "calibration", "rois": rois}
            runner = RestorationRunner(_DeterministicTextureBackend())

            ref = run_model_vs_bicubic_audition(
                cases=[case],
                runner=runner,
                output_dir=root / "ref_out",
                generate_html=False,
            )
            with (
                patch.object(regions, "_MEMMAP_PIXEL_THRESHOLD", 1),
                patch.object(restoration_runner, "_MEMMAP_PIXEL_THRESHOLD", 1),
                patch.object(tiler, "_MEMMAP_PIXEL_THRESHOLD", 1),
            ):
                mm_rep = run_model_vs_bicubic_audition(
                    cases=[case],
                    runner=runner,
                    output_dir=root / "mm_out",
                    raw_checkpoint_dir=root / "mm_ckpt",
                    generate_html=False,
                )

            self.assertEqual(mm_rep["cases"][0]["outcome"], ref["cases"][0]["outcome"])
            self.assertEqual(mm_rep["cases"][0]["detail_metrics"], ref["cases"][0]["detail_metrics"])
            self.assertEqual(
                Path(mm_rep["cases"][0]["candidate_path"]).read_bytes(),
                Path(ref["cases"][0]["candidate_path"]).read_bytes(),
            )
            self.assertEqual(
                Path(mm_rep["cases"][0]["bicubic_path"]).read_bytes(),
                Path(ref["cases"][0]["bicubic_path"]).read_bytes(),
            )
            self.assertTrue((root / "mm_ckpt" / "mm_case" / "checkpoint_receipt.json").is_file())


if __name__ == "__main__":
    unittest.main()
