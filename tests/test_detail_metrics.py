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

    def test_bounded_bool_plane_and_plateau_percentile_parity(self) -> None:
        from unittest.mock import patch

        from fidelis.eval import material_metrics, texture_metrics

        rng = np.random.default_rng(77)
        bic = np.full((96, 112, 3), 120, dtype=np.uint8)
        bic[16:48, 20:90] = rng.integers(80, 170, (32, 70, 3), dtype=np.uint8)
        cand = bic.copy()
        cand[16:48, 20:90] = np.clip(bic[16:48, 20:90].astype(np.int16) + 18, 0, 255).astype(np.uint8)
        rois = [
            {"id": "fab", "kind": "fabric", "policy": "texture_allowed", "rect": [8, 8, 96, 80]},
            {"id": "lock", "kind": "seam", "policy": "preserve", "rect": [40, 40, 20, 20]},
        ]

        ref_full = measure_scale_matched_metrics(cand, bic, rois=rois, roi_space="target", input_color_order="rgb")
        with texture_metrics._bool_plane((96, 112)) as mem_default:
            self.assertIsInstance(mem_default, np.ndarray)
            self.assertNotIsInstance(mem_default, np.memmap)
        with patch.object(texture_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024):
            with texture_metrics._bool_plane((96, 112)) as mem_mapped:
                self.assertIsInstance(mem_mapped, np.memmap)
                self.assertEqual(mem_mapped.dtype, np.dtype(bool))

        with (
            patch.object(texture_metrics, "_STRIP_ROWS", 17),
            patch.object(texture_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024),
            patch.object(texture_metrics, "_SPECTRAL_MEMORY_THRESHOLD", 1024),
            patch.object(texture_metrics, "_MAX_PERCENTILE_SAMPLES", 64),
            patch.object(material_metrics, "_MEMMAP_PIXEL_THRESHOLD", 1024),
            patch.object(material_metrics, "_ORIENTATION_STRIP_ROWS", 17),
        ):
            bounded_full = measure_scale_matched_metrics(
                cand, bic, rois=rois, roi_space="target", input_color_order="rgb"
            )

        self.assertEqual(bounded_full["interior_texture_passed"], ref_full["interior_texture_passed"])
        self.assertEqual(bounded_full["oversharpen_restraint_passed"], ref_full["oversharpen_restraint_passed"])
        self.assertEqual(bounded_full["fabric_weave_passed"], ref_full["fabric_weave_passed"])
        self.assertEqual(bounded_full["hardware_seam_passed"], ref_full["hardware_seam_passed"])
        self.assertEqual(
            bounded_full["interior_texture"]["interior_pixel_count"],
            ref_full["interior_texture"]["interior_pixel_count"],
        )
        self.assertEqual(
            bounded_full["oversharpening_restraint"]["contour_pixel_count"],
            ref_full["oversharpening_restraint"]["contour_pixel_count"],
        )
        for key in (
            "contour_overshoot_mean",
            "contour_overshoot_p95",
            "contour_overshoot_frac",
            "contour_nyquist_gain_vs_bicubic",
        ):
            self.assertAlmostEqual(
                bounded_full["oversharpening_restraint"][key],
                ref_full["oversharpening_restraint"][key],
                places=5,
            )

        # Verify plateau fallback matches np.percentile directly when window overflows max_samples.
        plateau = np.concatenate([
            np.zeros(400, dtype=np.float32),
            np.full(300, 12.5, dtype=np.float32),
            np.linspace(13.0, 20.0, 100, dtype=np.float32),
        ])
        got = texture_metrics._bounded_strip_percentiles(
            lambda: (plateau[i:i + 111] for i in range(0, plateau.size, 111)),
            (25.0, 80.0, 95.0),
            max_samples=32,
        )
        expected = [float(v) for v in np.percentile(plateau, (25.0, 80.0, 95.0))]
        for actual_val, expected_val in zip(got, expected):
            self.assertAlmostEqual(actual_val, expected_val, places=5)

        flat = np.full((64, 64, 3), 128, dtype=np.uint8)
        self.assertEqual(
            measure_oversharpening_restraint(flat, flat),
            {
                "contour_overshoot_mean": 0.0,
                "contour_overshoot_p95": 0.0,
                "contour_overshoot_frac": 0.0,
                "contour_nyquist_to_midband_ratio": 0.0,
                "contour_nyquist_gain_vs_bicubic": 1.0,
                "contour_pixel_count": 4096,
                "passed": True,
                "reason": None,
            },
        )

        # Verify F3 releases y_bic before allocating hp/FFT for y_cand (max 2 float32 planes concurrently).
        active_planes = 0
        max_active_planes = 0
        orig_float32_plane = texture_metrics._float32_plane

        from contextlib import contextmanager

        @contextmanager
        def _counting_float32_plane(shape):
            nonlocal active_planes, max_active_planes
            with orig_float32_plane(shape) as plane:
                active_planes += 1
                max_active_planes = max(max_active_planes, active_planes)
                try:
                    yield plane
                finally:
                    active_planes -= 1

        with patch.object(texture_metrics, "_float32_plane", side_effect=_counting_float32_plane):
            counted = measure_oversharpening_restraint(cand, bic, rois=rois)
        self.assertEqual(counted, ref_full["oversharpening_restraint"])
        self.assertEqual(active_planes, 0)
        self.assertLessEqual(max_active_planes, 2)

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

    def test_contour_excursion_single_pass_zero_plateau_and_active_row_parity(self) -> None:
        from unittest.mock import patch

        from fidelis.eval import texture_metrics

        h, w = 96, 96
        y_bic = np.full((h, w), 100.0, dtype=np.float32)
        y_bic[10:20, 10:80] = 200.0
        contour_band = np.zeros((h, w), dtype=bool)
        # Only rows 8..22 are active in strip 0; rows 60..70 active in strip 2.
        contour_band[8:22, 8:82] = True
        contour_band[60:70, 20:60] = True

        # Case 1: >95% zeros -> single pass, p95 == 0.0
        y_cand_zero = y_bic.copy()
        y_cand_zero[62:64, 30:35] = 110.0  # tiny overshoot (<5%)
        ref_zero = texture_metrics._contour_excursion(y_cand_zero, y_bic, contour_band)
        calls = 0
        orig_strips = texture_metrics._excursion_strips

        def _counting_strips(*args, **kwargs):
            nonlocal calls
            calls += 1
            return orig_strips(*args, **kwargs)

        with (
            patch.object(texture_metrics, "_STRIP_ROWS", 32),
            patch.object(texture_metrics, "_MAX_PERCENTILE_SAMPLES", 64),
            patch.object(texture_metrics, "_excursion_strips", side_effect=_counting_strips),
        ):
            bounded_zero = texture_metrics._contour_excursion(y_cand_zero, y_bic, contour_band)
        self.assertEqual(calls, 1)
        self.assertEqual(bounded_zero[1], 0.0)
        for a, b in zip(bounded_zero, ref_zero):
            self.assertAlmostEqual(a, b, places=5)

        # Case 2: boundary k0 == zero_count - 1, k1 == zero_count (total=22 -> idx=19.95 -> k0=19, k1=20)
        band_22 = np.zeros((h, w), dtype=bool)
        band_22[60, 20:42] = True  # 22 pixels
        y_cand_boundary = y_bic.copy()
        y_cand_boundary[60, 40:42] = 107.5  # 20 zeros, 2 nonzeros -> zero_count=20
        ref_b = texture_metrics._contour_excursion(y_cand_boundary, y_bic, band_22)
        with (
            patch.object(texture_metrics, "_STRIP_ROWS", 32),
            patch.object(texture_metrics, "_MAX_PERCENTILE_SAMPLES", 8),
        ):
            got_b = texture_metrics._contour_excursion(y_cand_boundary, y_bic, band_22)
            expected_lerp = texture_metrics._solve_single_percentile(
                lambda: texture_metrics._excursion_strips(y_cand_boundary, y_bic, band_22),
                22,
                0.0,
                7.5,
                95.0,
                8,
            )
        self.assertEqual(got_b[1], expected_lerp)
        for a, b in zip(got_b, ref_b):
            self.assertAlmostEqual(a, b, delta=1e-5)

        # Case 3: dense overshoot (>5% nonzero) with sparse active rows and scoped ROIs
        y_cand_dense = y_bic.copy()
        y_cand_dense[8:22, 8:82] += np.linspace(0.0, 9.0, 14, dtype=np.float32)[:, None]
        y_cand_dense[60:70, 20:60] += 3.5
        ref_dense = texture_metrics._contour_excursion(y_cand_dense, y_bic, contour_band)
        with (
            patch.object(texture_metrics, "_STRIP_ROWS", 32),
            patch.object(texture_metrics, "_MAX_PERCENTILE_SAMPLES", 64),
        ):
            bounded_dense = texture_metrics._contour_excursion(y_cand_dense, y_bic, contour_band)
        for a, b in zip(bounded_dense, ref_dense):
            self.assertAlmostEqual(a, b, places=5)

        # Case 4: _populate_contour_band with ROI spanning only middle strips matches full-strip reference
        cand_rgb = np.full((h, w, 3), 100, dtype=np.uint8)
        bic_rgb = np.full((h, w, 3), 100, dtype=np.uint8)
        bic_rgb[40:50, 30:60] = 200
        cand_rgb[40:50, 30:60] = 205
        roi = [{"id": "mid", "kind": "seam", "policy": "preserve", "rect": [25, 36, 40, 20]}]
        ref_roi = measure_oversharpening_restraint(cand_rgb, bic_rgb, rois=roi)
        with patch.object(texture_metrics, "_STRIP_ROWS", 24):
            strip_roi = measure_oversharpening_restraint(cand_rgb, bic_rgb, rois=roi)
        self.assertEqual(strip_roi, ref_roi)


if __name__ == "__main__":
    unittest.main()
