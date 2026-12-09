"""Unit tests for native 4x scale-matched detail metrics (F2, F3, F4)."""

from __future__ import annotations

import unittest
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter

from fidelis.eval.benchmark_suite import BenchmarkSuite
from fidelis.eval.detail_metrics import (
    measure_fabric_hardware_faithfulness,
    measure_interior_texture_retention,
    measure_oversharpening_restraint,
    measure_scale_matched_metrics,
)
from fidelis.eval.pipeline_metrics import measure_scale_matched_metrics as pm_measure_scale_matched

REPO = Path(__file__).resolve().parents[1]
COFFEE_CROP = REPO / "experiments/eval_crops/product_edges_real.png"
FABRIC_CROP = REPO / "experiments/eval_crops/fashion_fabric_real.png"


class DetailMetricsTests(unittest.TestCase):
    def test_scale_matched_unavailable_contract_preserves_all_gate_fields(self):
        source = np.zeros((4, 5, 3), dtype=np.uint8)
        report = measure_scale_matched_metrics(source, source[:2])
        self.assertEqual(report["reason"], "dimension_mismatch_silent_resizing_forbidden")
        self.assertEqual(report["candidate_dimensions"], [5, 4])
        self.assertEqual(report["bicubic_dimensions"], [5, 2])
        self.assertFalse(report["all_detail_gates_passed"])
        for key in ("interior_texture_passed", "oversharpen_restraint_passed",
                    "fabric_weave_passed", "hardware_seam_passed"):
            self.assertIsNone(report[key])

    def test_f2_interior_texture_on_coffee_4x_smoothed_vs_lanczos(self) -> None:
        with Image.open(COFFEE_CROP) as im:
            src_rgb = im.convert("RGB")
            sw, sh = src_rgb.size
            target_size = (sw * 4, sh * 4)
            bic_im = src_rgb.resize(target_size, Image.Resampling.BICUBIC)
            lanczos_im = src_rgb.resize(target_size, Image.Resampling.LANCZOS)
            smoothed_im = bic_im.filter(ImageFilter.GaussianBlur(radius=1.2))

        bic_rgb = np.asarray(bic_im)
        lanczos_rgb = np.asarray(lanczos_im)
        smoothed_rgb = np.asarray(smoothed_im)

        res_bic = measure_interior_texture_retention(bic_rgb, bic_rgb)
        self.assertTrue(res_bic["passed"])
        self.assertAlmostEqual(res_bic["interior_texture_variance_ratio"], 1.0, places=5)
        self.assertAlmostEqual(res_bic["interior_midband_energy_ratio"], 1.0, places=5)

        res_smooth = measure_interior_texture_retention(smoothed_rgb, bic_rgb)
        self.assertFalse(res_smooth["passed"])
        self.assertEqual(res_smooth["reason"], "texture_smoothed_below_bicubic")
        self.assertLess(res_smooth["interior_texture_variance_ratio"], 1.0)
        self.assertLess(res_smooth["interior_midband_energy_ratio"], 1.0)

        res_lanczos = measure_interior_texture_retention(lanczos_rgb, bic_rgb)
        self.assertTrue(res_lanczos["passed"])
        self.assertGreaterEqual(res_lanczos["interior_texture_variance_ratio"], 1.0)
        self.assertGreaterEqual(res_lanczos["interior_midband_energy_ratio"], 1.0)

    def test_f3_oversharpening_halo_fails_while_clean_detail_passes(self) -> None:
        with Image.open(COFFEE_CROP) as im:
            src_rgb = im.convert("RGB")
            sw, sh = src_rgb.size
            target_size = (sw * 4, sh * 4)
            bic_im = src_rgb.resize(target_size, Image.Resampling.BICUBIC)
            lanczos_im = src_rgb.resize(target_size, Image.Resampling.LANCZOS)
            sharpened_im = bic_im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=200, threshold=0))

        bic_rgb = np.asarray(bic_im)
        lanczos_rgb = np.asarray(lanczos_im)
        sharpened_rgb = np.asarray(sharpened_im)

        self.assertTrue(measure_oversharpening_restraint(bic_rgb, bic_rgb)["passed"])
        self.assertTrue(measure_oversharpening_restraint(lanczos_rgb, bic_rgb)["passed"])

        sharp_res = measure_oversharpening_restraint(sharpened_rgb, bic_rgb)
        self.assertFalse(sharp_res["passed"])
        self.assertEqual(sharp_res["reason"], "oversharpening_halo_ringing")
        self.assertGreater(sharp_res["contour_overshoot_p95"], 4.0)

    def test_f4_fabric_weave_coherence_and_hardware_seam_drift(self) -> None:
        # Synthetic directional diagonal weave + hard hardware edge
        h, w = 256, 256
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        weave = 128.0 + 45.0 * np.sin(2.0 * np.pi * (xx + yy) / 8.0)
        ref_rgb = np.stack([weave, weave, weave], axis=-1).clip(0, 255).astype(np.uint8)
        # Draw a crisp hardware bar in the bottom-right quadrant
        ref_rgb[160:224, 160:224] = 30
        ref_rgb[172:212, 172:212] = 225

        rois = [
            {"id": "fab1", "kind": "fabric", "policy": "texture_allowed", "rect": [16, 16, 112, 112]},
            {"id": "hw1", "kind": "hardware", "policy": "preserve", "rect": [152, 152, 80, 80]},
        ]

        # Exact match passes both fabric and hardware
        ok_res = measure_fabric_hardware_faithfulness(ref_rgb, ref_rgb, rois=rois)
        self.assertTrue(ok_res["fabric_weave_passed"])
        self.assertTrue(ok_res["hardware_seam_passed"])
        self.assertTrue(ok_res["passed"])

        # Orthogonal rotated weave (xx - yy instead of xx + yy) fails fabric orientation coherence
        bad_weave = 128.0 + 45.0 * np.sin(2.0 * np.pi * (xx - yy) / 8.0)
        bad_fab_rgb = ref_rgb.copy()
        bad_fab_rgb[16:128, 16:128] = np.stack([bad_weave, bad_weave, bad_weave], axis=-1).clip(0, 255).astype(np.uint8)[16:128, 16:128]
        bad_fab_res = measure_fabric_hardware_faithfulness(bad_fab_rgb, ref_rgb, rois=rois)
        self.assertFalse(bad_fab_res["fabric_weave_passed"])
        self.assertLess(bad_fab_res["fabric_reports"][0]["weave_orientation_coherence"], 0.80)

        # Shifted hardware ROI (3px shift) fails hardware_seam_passed
        shifted_hw = ref_rgb.copy()
        shifted_hw[152:232, 152:232] = np.roll(ref_rgb[152:232, 152:232], shift=3, axis=1)
        bad_hw_res = measure_fabric_hardware_faithfulness(shifted_hw, ref_rgb, rois=rois)
        self.assertFalse(bad_hw_res["hardware_seam_passed"])
        self.assertGreaterEqual(bad_hw_res["hardware_seam_reports"][0]["candidate_shift_px"], 2.0)

        # Locked-pixel mismatch fails hardware_seam_passed
        protected = np.zeros((h, w), dtype=np.float32)
        protected[160:224, 160:224] = 1.0
        tampered_master = ref_rgb.copy()
        tampered_master[180, 180] = [0, 0, 0]
        locked_fail = measure_fabric_hardware_faithfulness(
            ref_rgb, ref_rgb, rois=rois, protected=protected, master_rgb=tampered_master
        )
        self.assertFalse(locked_fail["hardware_seam_passed"])
        self.assertGreater(locked_fail["locked_pixel_mismatches"], 0)

    def test_f4_undersized_fabric_roi_is_unavailable_not_a_perfect_measurement(self) -> None:
        image = np.full((12, 12, 3), 128, dtype=np.uint8)
        result = measure_fabric_hardware_faithfulness(
            image,
            image,
            rois=[
                {
                    "id": "too-small-fabric",
                    "kind": "fabric",
                    "policy": "texture_allowed",
                    "rect": [2, 2, 3, 3],
                }
            ],
        )

        self.assertFalse(result["fabric_weave_passed"])
        self.assertTrue(result["fabric_measurement_unavailable"])
        report = result["fabric_reports"][0]
        self.assertFalse(report["passed"])
        self.assertEqual(report["reason"], "fabric_roi_too_small_to_measure")
        self.assertIsNone(report["weave_orientation_coherence"])

    def test_benchmark_suite_evaluate_4x_detail_and_dimension_mismatch(self) -> None:
        with Image.open(FABRIC_CROP) as im:
            src_rgb = np.asarray(im.convert("RGB"))
            sh, sw = src_rgb.shape[:2]
            bic_rgb = np.asarray(im.convert("RGB").resize((sw * 4, sh * 4), Image.Resampling.BICUBIC))

        rois_1x = [{"id": "fab_roi", "kind": "fabric", "policy": "texture_allowed", "rect": [10, 10, sw - 20, sh - 20]}]
        suite = BenchmarkSuite()
        rep = suite.evaluate_4x_detail(src_rgb, bic_rgb, rois=rois_1x)
        self.assertEqual(rep["status"], "measured")
        self.assertEqual(rep["native_dimensions"], [sw * 4, sh * 4])
        self.assertTrue(rep["all_detail_gates_passed"])
        self.assertEqual(rep["fabric_hardware"]["fabric_rois_evaluated"], 1)

        # Dimension mismatch must fail closed without silent resizing
        wrong_bgr = np.zeros((100, 100, 3), dtype=np.uint8)
        bic_bgr = cv2.cvtColor(bic_rgb, cv2.COLOR_RGB2BGR)
        mismatch = pm_measure_scale_matched(wrong_bgr, bic_bgr)
        self.assertEqual(mismatch["status"], "unavailable")
        self.assertEqual(mismatch["reason"], "dimension_mismatch_silent_resizing_forbidden")
        self.assertFalse(mismatch["all_detail_gates_passed"])
        self.assertIs(pm_measure_scale_matched, measure_scale_matched_metrics)

    def test_f2_f3_strip_and_memmap_match_in_memory_bit_for_bit(self) -> None:
        from unittest.mock import patch

        from fidelis.eval import texture_metrics

        with Image.open(FABRIC_CROP) as im:
            src_rgb = im.convert("RGB")
            sw, sh = src_rgb.size
            bic_rgb = np.asarray(src_rgb.resize((sw * 4, sh * 4), Image.Resampling.BICUBIC))
            cand_rgb = np.asarray(src_rgb.resize((sw * 4, sh * 4), Image.Resampling.LANCZOS))
        rois = [{"id": "fab", "kind": "fabric", "policy": "texture_allowed", "rect": [12, 16, sw * 2, sh * 2]}]

        expected_f2_full = measure_interior_texture_retention(cand_rgb, bic_rgb)
        expected_f2_roi = measure_interior_texture_retention(cand_rgb, bic_rgb, rois=rois)
        expected_f3_full = measure_oversharpening_restraint(cand_rgb, bic_rgb)
        expected_f3_roi = measure_oversharpening_restraint(cand_rgb, bic_rgb, rois=rois)

        with (
            patch.object(texture_metrics, "_STRIP_ROWS", 43),
            patch.object(texture_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024),
        ):
            self.assertEqual(measure_interior_texture_retention(cand_rgb, bic_rgb), expected_f2_full)
            self.assertEqual(measure_interior_texture_retention(cand_rgb, bic_rgb, rois=rois), expected_f2_roi)
            self.assertEqual(measure_oversharpening_restraint(cand_rgb, bic_rgb), expected_f3_full)
            self.assertEqual(measure_oversharpening_restraint(cand_rgb, bic_rgb, rois=rois), expected_f3_roi)

        with (
            patch.object(texture_metrics, "_STRIP_ROWS", 43),
            patch.object(texture_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024),
            patch.object(texture_metrics, "_MAX_PERCENTILE_SAMPLES", 512),
        ):
            f2_full = measure_interior_texture_retention(cand_rgb, bic_rgb)
            f2_roi = measure_interior_texture_retention(cand_rgb, bic_rgb, rois=rois)
            f3_full = measure_oversharpening_restraint(cand_rgb, bic_rgb)
            f3_roi = measure_oversharpening_restraint(cand_rgb, bic_rgb, rois=rois)
            self.assertEqual(f2_full, expected_f2_full)
            self.assertEqual(f2_roi, expected_f2_roi)
            self.assertEqual(f3_full["passed"], expected_f3_full["passed"])
            self.assertEqual(f3_full["contour_pixel_count"], expected_f3_full["contour_pixel_count"])
            self.assertEqual(f3_roi["passed"], expected_f3_roi["passed"])
            self.assertEqual(f3_roi["contour_pixel_count"], expected_f3_roi["contour_pixel_count"])
            for k in ("contour_overshoot_mean", "contour_overshoot_p95", "contour_overshoot_frac",
                      "contour_nyquist_to_midband_ratio", "contour_nyquist_gain_vs_bicubic"):
                self.assertAlmostEqual(f3_full[k], expected_f3_full[k], places=5)
                self.assertAlmostEqual(f3_roi[k], expected_f3_roi[k], places=5)

        with (
            patch.object(texture_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024),
            patch.object(texture_metrics, "_MAX_PERCENTILE_SAMPLES", 512),
            patch.object(texture_metrics, "_PERCENTILE_HIST_BINS", 16),
        ):
            def _iter_plateau():
                yield np.full(400, 7.5, dtype=np.float32)
                yield np.array([1.0, 2.0, 7.5, 19.0], dtype=np.float32)
                yield np.full(400, 7.5, dtype=np.float32)

            expected_plat = float(np.percentile(np.concatenate(list(_iter_plateau())), 90.0))
            actual_plat = texture_metrics._bounded_stream_percentile(_iter_plateau, 90.0, 804)
            self.assertEqual(actual_plat, expected_plat)

            flat = np.full((64, 64, 3), 128, dtype=np.uint8)
            self.assertEqual(
                measure_oversharpening_restraint(flat, flat),
                {"contour_overshoot_mean": 0.0, "contour_overshoot_p95": 0.0, "contour_overshoot_frac": 0.0,
                 "contour_nyquist_to_midband_ratio": 0.0, "contour_nyquist_gain_vs_bicubic": 1.0,
                 "contour_pixel_count": 4096, "passed": True, "reason": None},
            )
            with texture_metrics._bool_plane((64, 64)) as mask_mm:
                self.assertIsInstance(mask_mm, np.memmap)
                self.assertEqual(mask_mm.dtype, bool)

    def test_fabric_memmap_luminance_and_zero_mean_match_reference(self) -> None:
        from unittest.mock import patch

        from fidelis.eval import material_metrics, texture_metrics
        from fidelis.eval.material_metrics import measure_fabric_hardware_faithfulness

        rng = np.random.default_rng(77)
        bic = rng.integers(0, 256, (96, 84, 3), dtype=np.uint8)
        cand = np.clip(bic.astype(np.int16) + rng.integers(-6, 7, (96, 84, 3)), 0, 255).astype(np.uint8)
        rois = [{"id": "fab", "kind": "fabric", "policy": "texture_allowed", "rect": [8, 8, 64, 64]}]
        ref = measure_fabric_hardware_faithfulness(cand, bic, rois=rois)

        with (
            patch.object(texture_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024),
            patch.object(material_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024),
            patch.object(material_metrics, "_SPECTRAL_MEMORY_THRESHOLD", 0),
        ):
            actual = measure_fabric_hardware_faithfulness(cand, bic, rois=rois)
        self.assertEqual(actual["fabric_weave_passed"], ref["fabric_weave_passed"])
        for key in ("weave_orientation_coherence", "weave_fft_coherence", "weave_energy_ratio"):
            self.assertAlmostEqual(
                actual["fabric_reports"][0][key],
                ref["fabric_reports"][0][key],
                places=5,
            )

    def test_nonfinite_float_input_fails_closed_via_strip_check(self) -> None:
        from unittest.mock import patch

        from fidelis.eval import texture_metrics

        cand = np.full((24, 16, 3), 128.0, dtype=np.float32)
        bic = np.full((24, 16, 3), 128.0, dtype=np.float32)
        cand[20, 5, 1] = np.nan

        with patch.object(texture_metrics, "_STRIP_ROWS", 8):
            f2 = measure_interior_texture_retention(cand, bic)
            f3 = measure_oversharpening_restraint(cand, bic)
            full = measure_scale_matched_metrics(cand, bic, input_color_order="rgb")

        self.assertEqual(f2["reason"], "nonfinite_input")
        self.assertFalse(f2["passed"])
        self.assertEqual(f3["reason"], "nonfinite_input")
        self.assertFalse(f3["passed"])
        self.assertEqual(full["reason"], "nonfinite_input")
        self.assertFalse(full["all_detail_gates_passed"])


if __name__ == "__main__":
    unittest.main()
