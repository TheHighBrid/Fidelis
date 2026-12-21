"""Bit-exactness and strip-boundary equivalence tests for bounded composition, drift, and material metrics (#129)."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cv2
import numpy as np

from fidelis.eval import material_metrics, spectral_memory
from fidelis.eval.material_metrics import measure_fabric_hardware_faithfulness
from fidelis.postprocess import regions, roi_protection


def _reference_compose(
    base,
    texture,
    *,
    skin=None,
    hair=None,
    fabric=None,
    protected=None,
    confidence=None,
    edge_guard=None,
    interior_texture=None,
    blend=None,
    output_dtype=None,
):
    if blend is None:
        blend = regions.RegionBlend()
    target_dtype = np.dtype(output_dtype if output_dtype is not None else base.dtype)
    source_max = np.iinfo(base.dtype).max
    output_max = np.iinfo(target_dtype).max
    shape = base.shape[:2]

    def _m(v):
        return np.zeros(shape, dtype=np.float32) if v is None else np.asarray(v, dtype=np.float32)

    skin_m, hair_m, fabric_m = _m(skin), _m(hair), _m(fabric)
    prot_m, conf_m, edge_m = _m(protected), _m(confidence), _m(edge_guard)
    if interior_texture is not None:
        edge_m = edge_m * (1.0 - _m(interior_texture))
    total = np.maximum(1.0, skin_m + hair_m + fabric_m)
    alpha = (skin_m * blend.skin + hair_m * blend.hair + fabric_m * blend.fabric) / total
    alpha *= conf_m * (1.0 - prot_m)
    alpha *= 1.0 - edge_m * blend.edge_protection
    alpha = np.clip(alpha, 0.0, 1.0)

    def _lin(img):
        smax = np.iinfo(img.dtype).max
        srgb = np.arange(smax + 1, dtype=np.float32) / smax
        return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)[img]

    linear = _lin(base) * (1.0 - alpha[..., None]) + _lin(texture) * alpha[..., None]
    srgb = np.where(
        linear <= 0.0031308,
        linear * 12.92,
        1.055 * np.maximum(linear, 0) ** (1 / 2.4) - 0.055,
    )
    res = np.clip(np.rint(srgb * output_max), 0, output_max).astype(target_dtype)
    locked = (prot_m == 1.0) | (alpha == 0.0)
    res[locked] = base[locked].astype(target_dtype) * (output_max // source_max)
    return res, alpha


class BoundedCompositionDriftTests(unittest.TestCase):
    def test_large_roi_measurement_preserves_configurable_coherence_boundary(self):
        rng = np.random.default_rng(41)
        base = rng.integers(0, 256, (1024, 1024, 3), dtype=np.uint8)
        candidate = np.roll(base, 1, axis=1)
        images = roi_protection._DriftImages(base, candidate, None, None)
        rect = (0, 0, 1024, 1024)
        reference = images.make_window(0, 0, 1024, 1024, 1).measure(rect, 1)
        measured = roi_protection._measure_roi_strips(images, rect, 1)
        self.assertEqual(measured, reference)
        coherence = reference[3]
        # Exercise both sides and equality at the unrounded configurable boundary.
        for threshold in (coherence - 1e-9, coherence, coherence + 1e-9):
            settings = roi_protection._DriftSettings(32, 1, 1.5, 2.5, threshold)
            self.assertEqual(
                roi_protection._roi_status(False, None, 0.0, measured[3], False, settings),
                roi_protection._roi_status(False, None, 0.0, coherence, False, settings),
            )

    def test_strip_compose_matches_full_frame_bit_for_bit_across_dtypes(self) -> None:
        rng = np.random.default_rng(129)
        h, w = 290, 173
        base8 = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        tex8 = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        skin = rng.uniform(0.0, 1.0, (h, w)).astype(np.float32)
        fabric = rng.uniform(0.0, 1.0, (h, w)).astype(np.float32)
        prot = (rng.uniform(0.0, 1.0, (h, w)) > 0.85).astype(np.float32)
        conf = rng.uniform(0.0, 1.0, (h, w)).astype(np.float32)
        edge = rng.uniform(0.0, 1.0, (h, w)).astype(np.float32)
        interior = (rng.uniform(0.0, 1.0, (h, w)) > 0.5).astype(np.float32)
        blend = regions.RegionBlend(skin=0.3, hair=0.2, fabric=0.4, edge_protection=0.6)

        with patch.object(regions, "_COMPOSE_STRIP_ROWS", 64):
            actual8, alpha8 = regions.compose_regions(
                base8,
                tex8,
                skin=skin,
                hair=None,
                fabric=fabric,
                protected=prot,
                confidence=conf,
                edge_guard=edge,
                interior_texture=interior,
                blend=blend,
            )
        ref8, ref_alpha8 = _reference_compose(
            base8,
            tex8,
            skin=skin,
            hair=None,
            fabric=fabric,
            protected=prot,
            confidence=conf,
            edge_guard=edge,
            interior_texture=interior,
            blend=blend,
        )
        np.testing.assert_array_equal(actual8, ref8)
        np.testing.assert_array_equal(alpha8, ref_alpha8)

        base16 = rng.integers(0, 65536, (h, w, 3), dtype=np.uint16)
        tex16 = rng.integers(0, 65536, (h, w, 3), dtype=np.uint16)
        with patch.object(regions, "_COMPOSE_STRIP_ROWS", 64):
            actual16, alpha16 = regions.compose_regions(
                base16,
                tex16,
                fabric=fabric,
                protected=prot,
                confidence=conf,
                blend=blend,
                output_dtype=np.uint16,
            )
        ref16, ref_alpha16 = _reference_compose(
            base16,
            tex16,
            fabric=fabric,
            protected=prot,
            confidence=conf,
            blend=blend,
            output_dtype=np.uint16,
        )
        np.testing.assert_array_equal(actual16, ref16)
        np.testing.assert_array_equal(alpha16, ref_alpha16)

    def test_strip_edge_guard_and_windowed_drift_match_full_frame_reference(self) -> None:
        rng = np.random.default_rng(130)
        h, w = 200, 180
        base = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        cand = base.copy()
        # Shift an interior band by 2px so drift blocks and ROIs trigger across strip boundaries.
        cand[50:140, 20:160] = np.roll(base[50:140, 20:160], shift=2, axis=1)
        master = cand.copy()
        master[0:10, 0:10] = base[0:10, 0:10]

        rois = [
            {"id": "corner_lock", "kind": "logo", "policy": "preserve", "override": None, "rect": [0, 0, 24, 24]},
            {"id": "edge_seam", "kind": "seam", "policy": "preserve", "override": None, "rect": [1, 60, 30, 32]},
            {"id": "mid_fabric", "kind": "fabric", "policy": "texture_allowed", "override": None, "rect": [40, 56, 48, 48]},
            {"id": "bottom_hw", "kind": "hardware", "policy": "preserve", "override": None, "rect": [w - 28, h - 28, 28, 28]},
        ]
        with patch.object(roi_protection, "_DRIFT_STRIP_ROWS", 32):
            masks, _ = roi_protection.build_roi_protection_masks(base, rois, use_sobel_heuristic=True)
            report = roi_protection.screen_internal_drift(
                base,
                cand,
                rois=rois,
                protected=masks["protected"],
                master=master,
                block_size=32,
                search_radius=4,
            )

        # Reference full-frame Sobel edge guard and full-frame drift luminance/gradients
        lum = roi_protection._luminance(base)
        gx, gy, mag = roi_protection._gradients(lum)
        ref_scale = max(float(np.percentile(mag, 95)), 25.0)
        expected_sobel = np.clip((mag / ref_scale) * 0.35, 0.0, 0.65).astype(np.float32)
        expected_sobel[masks["interior_texture"] == 1.0] = 0.0
        np.testing.assert_array_equal(masks["edge_guard"], expected_sobel)

        ref_cand_lum = roi_protection._luminance(cand)
        ref_cand_grads = roi_protection._gradients(ref_cand_lum)
        for rrep, roi in zip(report["roi_reports"], rois):
            x, y, rw, rh = roi["rect"]
            dx, dy, imp = roi_protection._estimate_patch_shift(lum, ref_cand_lum, y, x, y + rh, x + rw, 4)
            coh = roi_protection._gradient_coherence(
                gx[y:y + rh, x:x + rw],
                gy[y:y + rh, x:x + rw],
                mag[y:y + rh, x:x + rw],
                ref_cand_grads[0][y:y + rh, x:x + rw],
                ref_cand_grads[1][y:y + rh, x:x + rw],
                ref_cand_grads[2][y:y + rh, x:x + rw],
            )
            self.assertEqual(rrep["candidate_shift_vec"], [dx, dy])
            self.assertEqual(rrep["candidate_shift_improvement"], round(imp, 3))
            self.assertEqual(rrep["candidate_edge_coherence"], round(coh, 4) if coh is not None else None)
        self.assertGreater(report["locked_pixel_mismatches"], 0)

    def test_roi_cropped_material_metrics_match_full_frame_dilate_and_erode(self) -> None:
        rng = np.random.default_rng(131)
        h, w = 310, 190
        bic = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        cand = np.clip(bic.astype(np.int16) + rng.integers(-12, 13, (h, w, 3)), 0, 255).astype(np.uint8)
        rois = [
            {"id": "edge_hw", "kind": "hardware", "policy": "preserve", "override": None, "rect": [0, 1, 24, 24]},
            {"id": "far_seam", "kind": "seam", "policy": "preserve", "override": None, "rect": [w - 20, h - 22, 20, 22]},
            {"id": "weave", "kind": "fabric", "policy": "texture_allowed", "override": None, "rect": [30, 40, 64, 64]},
        ]
        res = measure_fabric_hardware_faithfulness(cand, bic, rois=rois)

        # Reference full-frame luminance + dilate/erode
        y_bic = 0.2126 * bic[:, :, 0].astype(np.float32) + 0.7152 * bic[:, :, 1].astype(np.float32) + 0.0722 * bic[:, :, 2].astype(np.float32)
        y_cand = 0.2126 * cand[:, :, 0].astype(np.float32) + 0.7152 * cand[:, :, 1].astype(np.float32) + 0.0722 * cand[:, :, 2].astype(np.float32)
        k5 = np.ones((5, 5), np.uint8)
        lmax = cv2.dilate(y_bic, k5)
        lmin = cv2.erode(y_bic, k5)
        for hrep, roi in zip(res["hardware_seam_reports"], rois[:2]):
            rx, ry, rw, rh = roi["rect"]
            over = np.maximum(0.0, y_cand[ry:ry + rh, rx:rx + rw] - lmax[ry:ry + rh, rx:rx + rw])
            under = np.maximum(0.0, lmin[ry:ry + rh, rx:rx + rw] - y_cand[ry:ry + rh, rx:rx + rw])
            self.assertEqual(hrep["max_overshoot_luma"], round(float(max(over.max(), under.max())), 6))
            self.assertEqual(hrep["overshoot_fraction"], round(float(np.mean(np.maximum(over, under) > 4.0)), 6))

    def test_bounded_orientation_and_weave_spectrum_match_reference(self) -> None:
        rng = np.random.default_rng(132)
        for h, w in ((137, 193), (128, 160)):
            with self.subTest(shape=(h, w)):
                yr = rng.uniform(0.0, 255.0, (h, w)).astype(np.float32)
                yc = np.clip(yr + rng.normal(0.0, 4.0, (h, w)).astype(np.float32), 0.0, 255.0)
                with patch.object(material_metrics, "_ORIENTATION_STRIP_ROWS", 32):
                    coh = material_metrics._orientation_coherence(yr, yc)
                jxx_r, jxy_r, jyy_r, jxx_c, jxy_c, jyy_c = material_metrics._structure_tensors(yr, yc)
                tr = jxx_r + jyy_r
                ce = np.sqrt((jxx_r - jyy_r) ** 2 + 4.0 * (jxy_r ** 2))
                mask = (tr > 10.0) & ((ce / (tr + 1e-6)) > 0.15)
                th_r = 0.5 * np.arctan2(2.0 * jxy_r, jxx_r - jyy_r)
                th_c = 0.5 * np.arctan2(2.0 * jxy_c, jxx_c - jyy_c)
                ref_coh = float(np.sum(ce[mask] * np.cos(2.0 * (th_c[mask] - th_r[mask]))) / np.sum(ce[mask]))
                self.assertAlmostEqual(coh, ref_coh, places=5)

                ref_fft, ref_ratio = material_metrics._weave_spectrum(yr, yc, h, w)
                with patch.object(material_metrics, "_SPECTRAL_MEMORY_THRESHOLD", 0):
                    bnd_fft, bnd_ratio = material_metrics._weave_spectrum(yr, yc, h, w)
                self.assertAlmostEqual(bnd_fft, ref_fft, places=5)
                self.assertAlmostEqual(bnd_ratio, ref_ratio, places=5)

        flat = np.full((64, 64), 120.0, dtype=np.float32)
        with patch.object(material_metrics, "_ORIENTATION_STRIP_ROWS", 16):
            self.assertAlmostEqual(material_metrics._orientation_coherence(flat, flat), 1.0, places=6)
        with patch.object(material_metrics, "_SPECTRAL_MEMORY_THRESHOLD", 0):
            self.assertEqual(material_metrics._weave_spectrum(flat, flat, 64, 64), (1.0, 1.0))

    def test_spectral_weave_coherence_cleans_scratch_on_error(self) -> None:
        arr = np.ones((16, 16), dtype=np.float32)
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(spectral_memory, "_column_transform", side_effect=OSError("io fail")):
                with self.assertRaisesRegex(OSError, "io fail"):
                    spectral_memory.spectral_weave_coherence(arr, arr, scratch_dir=directory, block_size=4)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_return_alpha_false_and_optional_guard_masks_preserve_exact_parity(self) -> None:
        from PIL import Image
        from fidelis.engine.restoration_runner import ImportedRestorationBackend, RestorationRunner

        rng = np.random.default_rng(133)
        h, w = 128, 128
        base = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        tex = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        fabric = rng.uniform(0.0, 1.0, (h, w)).astype(np.float32)
        prot = (rng.uniform(0.0, 1.0, (h, w)) > 0.8).astype(np.float32)
        conf = rng.uniform(0.0, 1.0, (h, w)).astype(np.float32)
        edge = rng.uniform(0.0, 0.5, (h, w)).astype(np.float32)

        res_with_alpha, alpha = regions.compose_regions(
            base, tex, fabric=fabric, protected=prot, confidence=conf, edge_guard=edge
        )
        res_no_alpha, no_alpha = regions.compose_regions(
            base, tex, fabric=fabric, protected=prot, confidence=conf, edge_guard=edge, return_alpha=False
        )
        self.assertIsNotNone(alpha)
        self.assertIsNone(no_alpha)
        np.testing.assert_array_equal(res_no_alpha, res_with_alpha)

        rois = [
            {"id": "hw", "kind": "hardware", "policy": "preserve", "override": None, "rect": [0, 0, 32, 32]},
            {"id": "fab", "kind": "fabric", "policy": "texture_allowed", "override": None, "rect": [40, 40, 64, 64]},
            {"id": "skin", "kind": "skin", "policy": "preserve", "override": "unlock", "rect": [80, 16, 32, 32]},
        ]
        with patch.object(roi_protection, "_DRIFT_STRIP_ROWS", 32):
            full_masks, full_receipt = roi_protection.build_roi_protection_masks(
                base, rois, existing_protected=prot, existing_edge_guard=edge, use_sobel_heuristic=True
            )
            lean_masks, lean_receipt = roi_protection.build_roi_protection_masks(
                base, rois, existing_protected=prot, existing_edge_guard=edge, use_sobel_heuristic=True,
                include_masks=("protected",),
            )
            np.testing.assert_array_equal(lean_masks["protected"], full_masks["protected"])
            self.assertEqual(set(lean_masks.keys()), {"protected"})
            self.assertEqual(lean_receipt, full_receipt)

            full_drift = roi_protection.screen_internal_drift(
                base, tex, rois=rois, protected=full_masks["protected"]
            )
            lean_drift = roi_protection.screen_internal_drift(
                base, tex, rois=rois, protected=full_masks["protected"], include_drift_guard_mask=False
            )
            full_drift.pop("drift_guard_mask")
            self.assertNotIn("drift_guard_mask", lean_drift)
            self.assertEqual(lean_drift, full_drift)

        src = rng.integers(20, 235, (32, 32, 3), dtype=np.uint8)
        with tempfile.TemporaryDirectory() as tmp:
            cand_path = Path(tmp) / "case.png"
            cand = rng.integers(0, 256, (128, 128, 3), dtype=np.uint8)
            Image.fromarray(cand).save(cand_path)
            runner = RestorationRunner(ImportedRestorationBackend(image_path=cand_path))
            for case_rois in (rois, rois[:1], []):
                with self.subTest(rois=case_rois):
                    full_res = runner.run(src, scale=4, rois=case_rois, roi_space="target", case_id="case")
                    lean_res = runner.run(
                        src, scale=4, rois=case_rois, roi_space="target", case_id="case",
                        include_drift_guard_mask=False,
                    )
                    np.testing.assert_array_equal(lean_res.image, full_res.image)
                    self.assertEqual(lean_res.guard_receipt, full_res.guard_receipt)
                    full_d = dict(full_res.drift_report or {})
                    full_d.pop("drift_guard_mask", None)
                    self.assertEqual(lean_res.drift_report, full_d)
                    self.assertNotIn("drift_guard_mask", lean_res.drift_report or {})

    def test_bounded_sobel_percentile_and_plateau_stay_within_sample_budget(self) -> None:
        rng = np.random.default_rng(133)
        flat_mostly = np.full((96, 88, 3), 40, dtype=np.uint8)
        flat_mostly[82:, :] = rng.integers(0, 256, (14, 88, 3), dtype=np.uint8)
        plateau_with_sparse_edges = np.full((96, 88, 3), 40, dtype=np.uint8)
        plateau_with_sparse_edges[88:, 70:] = rng.integers(0, 256, (8, 18, 3), dtype=np.uint8)
        scenes = [
            ("textured", rng.integers(0, 256, (131, 149, 3), dtype=np.uint8)),
            ("uniform", np.full((64, 72, 3), 128, dtype=np.uint8)),
            ("mostly_flat_with_edges", flat_mostly),
            ("plateau_at_95th", plateau_with_sparse_edges),
        ]
        for label, base in scenes:
            with self.subTest(scene=label):
                lum = roi_protection._luminance(base)
                _, _, mag = roi_protection._gradients(lum)
                expected_scale = max(float(np.percentile(mag, 95)), 25.0)
                with (
                    patch.object(roi_protection, "_EDGE_GUARD_MEM_THRESHOLD", 0),
                    patch.object(roi_protection, "_DRIFT_STRIP_ROWS", 16),
                    patch.object(roi_protection, "_MAX_PERCENTILE_SAMPLES", 512),
                ):
                    bounded_scale = roi_protection.compute_sobel_ref_scale(base)
                    self.assertLessEqual(abs(bounded_scale - expected_scale), 1e-4)
                    masks, _ = roi_protection.build_roi_protection_masks(
                        base,
                        [{"id": "fab", "kind": "fabric", "policy": "texture_allowed", "rect": [8, 8, 24, 24]}],
                        use_sobel_heuristic=True,
                    )
                expected_guard = np.clip((mag / expected_scale) * 0.35, 0.0, 0.65).astype(np.float32)
                expected_guard[8:32, 8:32] = 0.0
                np.testing.assert_allclose(masks["edge_guard"], expected_guard, atol=1e-6)

    def test_streaming_runner_guard_and_drift_match_full_frame_reference_bit_for_bit(self) -> None:
        from PIL import Image
        from fidelis.engine.restoration_runner import RestorationRunner

        rng = np.random.default_rng(134)
        src = rng.integers(10, 245, (32, 28, 3), dtype=np.uint8)
        th, tw = src.shape[0] * 4, src.shape[1] * 4

        class _PerturbedBackend:
            model_id = "perturbed"
            backend_name = "perturbed"
            weights_sha256 = "0" * 64

            def restore(self, source_rgb, *, base_4x, scale, target_shape, case_id=None):
                cand = np.clip(
                    base_4x.astype(np.int16) + rng.integers(-25, 26, target_shape), 0, 255
                ).astype(np.uint8)
                cand[40:72, 40:72] = np.roll(base_4x[40:72, 40:72], shift=2, axis=1)
                return cand, {"test": True}

        rois = [
            {"id": "logo_lock", "kind": "logo", "policy": "preserve", "override": None, "rect": [4, 4, 28, 28]},
            {"id": "skin_tex", "kind": "skin", "policy": "texture_allowed", "override": None, "rect": [12, 36, 36, 40]},
            {"id": "hair_tex", "kind": "hair", "policy": "texture_allowed", "override": None, "rect": [36, 12, 32, 32]},
            {"id": "fab_tex", "kind": "fabric", "policy": "texture_allowed", "override": None, "rect": [44, 44, 44, 48]},
            {"id": "forced_lock", "kind": "fabric", "policy": "texture_allowed", "override": "lock", "rect": [52, 52, 16, 16]},
            {"id": "unlocked_seam", "kind": "seam", "policy": "preserve", "override": "unlock", "rect": [72, 20, 24, 24]},
        ]
        blend = regions.RegionBlend(skin=0.6, hair=0.4, fabric=0.8, edge_protection=0.5)
        runner = RestorationRunner(_PerturbedBackend())

        for use_sobel in (False, True):
            with self.subTest(use_sobel=use_sobel):
                with (
                    patch.object(regions, "_COMPOSE_STRIP_ROWS", 16),
                    patch.object(roi_protection, "_DRIFT_STRIP_ROWS", 16),
                    patch.object(roi_protection, "_EDGE_GUARD_MEM_THRESHOLD", 0),
                ):
                    res = runner.run(
                        src, scale=4, rois=rois, roi_space="target",
                        apply_texture_guard=True, blend=blend,
                        use_sobel_heuristic=use_sobel, include_drift_guard_mask=False,
                    )

                base_4x = np.asarray(
                    Image.fromarray(src).resize((tw, th), Image.Resampling.BICUBIC),
                    dtype=np.uint8,
                )
                ref_masks, ref_receipt = roi_protection.build_roi_protection_masks(
                    base_4x, rois, use_sobel_heuristic=use_sobel
                )
                skin_m = np.zeros((th, tw), dtype=np.float32)
                hair_m = np.zeros((th, tw), dtype=np.float32)
                fab_m = np.zeros((th, tw), dtype=np.float32)
                skin_m[36:76, 12:48] = 1.0
                hair_m[12:44, 36:68] = 1.0
                fab_m[44:92, 44:88] = 1.0
                fab_m[52:68, 52:68] = 1.0
                fab_m[20:44, 72:96] = 1.0
                unlock_m = np.zeros((th, tw), dtype=np.float32)
                unlock_m[20:44, 72:96] = 1.0
                perm = np.maximum(
                    ref_masks["interior_texture"],
                    np.clip(skin_m + hair_m + fab_m, 0.0, 1.0),
                )
                perm = np.maximum(perm, unlock_m) * (1.0 - ref_masks["protected"])
                ref_img, _ = _reference_compose(
                    base_4x, res.raw_candidate,
                    skin=skin_m * perm, hair=hair_m * perm, fabric=fab_m * perm,
                    protected=ref_masks["protected"], confidence=perm,
                    edge_guard=ref_masks["edge_guard"], interior_texture=perm, blend=blend,
                )
                ref_drift = roi_protection.screen_internal_drift(
                    base_4x, ref_img, rois=rois, protected=ref_masks["protected"],
                    include_drift_guard_mask=False,
                )
                np.testing.assert_array_equal(res.image, ref_img)
                self.assertEqual(res.guard_receipt, ref_receipt)
                self.assertEqual(res.drift_report, ref_drift)

                corrupt = ref_img.copy()
                corrupt[8, 8, 0] ^= 0xFF
                corr_ref = roi_protection.screen_internal_drift(
                    base_4x, ref_img, rois=rois, protected=ref_masks["protected"],
                    master=corrupt, include_drift_guard_mask=False,
                )
                corr_bnd = roi_protection.screen_internal_drift(
                    base_4x, ref_img, rois=rois, master=corrupt,
                    include_drift_guard_mask=False, lock_from_rois=True,
                )
                self.assertEqual(corr_bnd, corr_ref)
                self.assertGreater(corr_bnd["locked_pixel_mismatches"], 0)

    def test_absent_optional_masks_avoid_full_frame_allocations(self) -> None:
        rng = np.random.default_rng(135)
        h, w = 96, 80
        base = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        rois = [
            {"id": "logo_lock", "kind": "logo", "policy": "preserve", "override": None, "rect": [4, 4, 24, 24]},
            {"id": "fab_tex", "kind": "fabric", "policy": "texture_allowed", "override": None, "rect": [32, 32, 32, 32]},
        ]
        real_zeros = np.zeros
        full_zero_calls: list[tuple[tuple[int, ...], np.dtype]] = []

        def _spy_zeros(shape, dtype=float, *args, **kwargs):
            if tuple(shape) == (h, w):
                full_zero_calls.append((tuple(shape), np.dtype(dtype)))
            return real_zeros(shape, dtype=dtype, *args, **kwargs)

        with (
            patch.object(roi_protection, "_DRIFT_STRIP_ROWS", 32),
            patch.object(roi_protection.np, "zeros", side_effect=_spy_zeros),
        ):
            prot_only, prot_receipt = roi_protection.build_roi_protection_masks(
                base, rois, include_masks=("protected",)
            )
            self.assertEqual(full_zero_calls, [])

            edge_only, edge_receipt = roi_protection.build_roi_protection_masks(
                base, rois, use_sobel_heuristic=False, include_masks=("edge_guard",)
            )
            self.assertEqual(full_zero_calls, [((h, w), np.dtype(np.float32))])

        zero_f32 = real_zeros((h, w), dtype=np.float32)
        zero_u8 = real_zeros((h, w), dtype=np.uint8)
        ref_masks, ref_receipt = roi_protection.build_roi_protection_masks(
            base, rois, existing_protected=zero_f32, existing_edge_guard=zero_f32, use_sobel_heuristic=False
        )
        np.testing.assert_array_equal(prot_only["protected"], ref_masks["protected"])
        np.testing.assert_array_equal(edge_only["edge_guard"], ref_masks["edge_guard"])
        self.assertEqual(prot_receipt, ref_receipt)
        self.assertEqual(edge_receipt, ref_receipt)

        u8_masks, u8_receipt = roi_protection.build_roi_protection_masks(
            base, rois, existing_protected=zero_u8, existing_edge_guard=zero_u8, use_sobel_heuristic=True
        )
        none_masks, none_receipt = roi_protection.build_roi_protection_masks(
            base, rois, use_sobel_heuristic=True
        )
        for key in ("protected", "edge_guard", "hard_contour", "interior_texture"):
            np.testing.assert_array_equal(u8_masks[key], none_masks[key])
        self.assertEqual(u8_receipt, none_receipt)

        with self.assertRaises(ValueError):
            roi_protection.build_roi_protection_masks(
                base, rois, existing_protected=np.full((h, w), 1.5, dtype=np.float32)
            )

    def test_bounded_hardware_overshoot_and_locked_mismatches_match_reference(self) -> None:
        rng = np.random.default_rng(136)
        h, w = 80, 64
        bic = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        cand = np.clip(bic.astype(np.int16) + rng.integers(-12, 13, (h, w, 3)), 0, 255).astype(np.uint8)

        # Verify strip-wise _hardware_roi_overshoot matches full-ROI cv2.dilate/erode across ROI borders.
        kernel5 = np.ones((5, 5), np.uint8)
        rects = ([0, 0, w, h], [5, 7, 45, 58], [w - 12, h - 14, 12, 14])
        for rx, ry, rw, rh in rects:
            px0, py0 = max(0, rx - 2), max(0, ry - 2)
            px1, py1 = min(w, rx + rw + 2), min(h, ry + rh + 2)
            yc_roi = (
                0.2126 * cand[ry:ry + rh, rx:rx + rw, 0].astype(np.float32)
                + 0.7152 * cand[ry:ry + rh, rx:rx + rw, 1].astype(np.float32)
                + 0.0722 * cand[ry:ry + rh, rx:rx + rw, 2].astype(np.float32)
            )
            yb_pad = (
                0.2126 * bic[py0:py1, px0:px1, 0].astype(np.float32)
                + 0.7152 * bic[py0:py1, px0:px1, 1].astype(np.float32)
                + 0.0722 * bic[py0:py1, px0:px1, 2].astype(np.float32)
            )
            ix0, iy0 = rx - px0, ry - py0
            lmax = cv2.dilate(yb_pad, kernel5)[iy0:iy0 + rh, ix0:ix0 + rw]
            lmin = cv2.erode(yb_pad, kernel5)[iy0:iy0 + rh, ix0:ix0 + rw]
            over = np.maximum(np.float32(0.0), yc_roi - lmax)
            under = np.maximum(np.float32(0.0), lmin - yc_roi)
            ref_max = float(max(over.max(), under.max()))
            ref_frac = float(np.mean(np.maximum(over, under) > 4.0))

            with patch.object(material_metrics, "_STRIP_ROWS", 16):
                got_max, got_frac = material_metrics._hardware_roi_overshoot(
                    [rx, ry, rw, rh], cand, bic, kernel5
                )
            self.assertEqual(got_max, ref_max)
            self.assertEqual(got_frac, ref_frac)

        # Verify _locked_mismatches_without_rois avoids full-frame float32 copy and matches reference.
        prot_u8 = (rng.uniform(0.0, 1.0, (h, w)) > 0.7).astype(np.uint8)
        master = bic.copy()
        master[prot_u8 == 1] = cand[prot_u8 == 1]
        expected_mismatches = int(np.sum(np.any(master[prot_u8 == 1] != bic[prot_u8 == 1], axis=-1)))
        real_asarray = np.asarray
        full_f32_calls: list[tuple[tuple[int, ...], np.dtype]] = []

        def _spy_asarray(a, dtype=None, *args, **kwargs):
            res = real_asarray(a, dtype=dtype, *args, **kwargs)
            if dtype is not None and np.dtype(dtype) == np.float32 and res.shape == (h, w):
                full_f32_calls.append((res.shape, res.dtype))
            return res

        with (
            patch.object(material_metrics, "_STRIP_ROWS", 16),
            patch.object(material_metrics.np, "asarray", side_effect=_spy_asarray),
        ):
            got_mismatches = material_metrics._locked_mismatches_without_rois(
                bic, cand, prot_u8, master
            )
        self.assertEqual(got_mismatches, expected_mismatches)
        self.assertEqual(full_f32_calls, [])

    def test_roi_only_drift_screening_and_hardware_faithfulness_skip_full_frame_blocks_and_guard(self) -> None:
        rng = np.random.default_rng(137)
        h, w = 96, 80
        bic = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        cand = bic.copy()
        cand[10:34, 10:34] = np.roll(bic[10:34, 10:34], shift=2, axis=1)
        cand[48:72, 40:64] = np.clip(bic[48:72, 40:64].astype(np.int16) + 20, 0, 255).astype(np.uint8)
        prot = np.zeros((h, w), dtype=np.float32)
        prot[10:34, 10:34] = 1.0
        master = bic.copy()
        master[12, 12] = [255 ^ int(bic[12, 12, 0]), int(bic[12, 12, 1]), int(bic[12, 12, 2])]

        rois = [
            {"id": "hw_shift", "kind": "hardware", "policy": "preserve", "override": None, "rect": [10, 10, 24, 24]},
            {"id": "seam_ok", "kind": "seam", "policy": "preserve", "override": None, "rect": [44, 12, 24, 24]},
            {"id": "fab_tex", "kind": "fabric", "policy": "texture_allowed", "override": None, "rect": [48, 48, 24, 24]},
        ]

        full_drift = roi_protection.screen_internal_drift(
            bic, cand, rois=rois[:2], protected=prot, master=master,
            shift_warn_px=1.0, shift_fail_px=2.0, min_edge_coherence=0.85,
        )
        with patch.object(roi_protection, "_screen_blocks", side_effect=AssertionError("unexpected _screen_blocks")):
            roi_only_drift = roi_protection.screen_internal_drift(
                bic, cand, rois=rois[:2], protected=prot, master=master,
                shift_warn_px=1.0, shift_fail_px=2.0, min_edge_coherence=0.85,
                include_drift_guard_mask=False, include_block_screening=False,
            )
        self.assertNotIn("drift_guard_mask", roi_only_drift)
        self.assertEqual(roi_only_drift["blocks_evaluated"], 0)
        self.assertEqual(roi_only_drift["blocks_flagged"], 0)
        self.assertEqual(roi_only_drift["max_block_shift_px"], 0.0)
        self.assertIsNone(roi_only_drift["min_block_coherence"])
        self.assertEqual(roi_only_drift["roi_reports"], full_drift["roi_reports"])
        self.assertEqual(roi_only_drift["locked_pixel_mismatches"], full_drift["locked_pixel_mismatches"])
        self.assertEqual(roi_only_drift["overall_verdict"], "FAIL")

        # Without master mismatch, verify PASS / FAIL_DRIFT parity as well
        full_nomaster = roi_protection.screen_internal_drift(
            bic, cand, rois=rois[:2], protected=prot,
            shift_warn_px=1.0, shift_fail_px=2.0, min_edge_coherence=0.85,
        )
        roi_nomaster = roi_protection.screen_internal_drift(
            bic, cand, rois=rois[:2], protected=prot,
            shift_warn_px=1.0, shift_fail_px=2.0, min_edge_coherence=0.85,
            include_drift_guard_mask=False, include_block_screening=False,
        )
        self.assertEqual(roi_nomaster["roi_reports"], full_nomaster["roi_reports"])
        self.assertEqual(roi_nomaster["overall_verdict"], "FAIL")

        real_zeros = np.zeros
        full_guard_allocs: list[tuple[tuple[int, ...], np.dtype]] = []

        def _spy_zeros(shape, dtype=float, *args, **kwargs):
            if tuple(shape) == (h, w) and np.dtype(dtype) == np.float32:
                full_guard_allocs.append((tuple(shape), np.dtype(dtype)))
            return real_zeros(shape, dtype=dtype, *args, **kwargs)

        ref_f4 = measure_fabric_hardware_faithfulness(cand, bic, rois=rois, protected=prot, master_rgb=master)
        with (
            patch.object(roi_protection, "_screen_blocks", side_effect=AssertionError("unexpected _screen_blocks")),
            patch.object(roi_protection.np, "zeros", side_effect=_spy_zeros),
        ):
            opt_f4 = measure_fabric_hardware_faithfulness(cand, bic, rois=rois, protected=prot, master_rgb=master)
        self.assertEqual(full_guard_allocs, [])
        self.assertEqual(opt_f4, ref_f4)

    def test_bounded_screen_roi_and_hardware_drift_match_reference(self) -> None:
        rng = np.random.default_rng(137)
        h, w = 96, 80
        base = rng.integers(0, 256, (h, w, 3), dtype=np.uint8)
        cand = base.copy()
        # Shift an interior patch by (2, -1) and add variation across strip boundaries.
        cand[10:70, 8:60] = np.roll(base[10:70, 8:60], shift=(-1, 2), axis=(0, 1))
        master = cand.copy()
        # Leave top strip unlocked-only and perturb bottom strip inside a locked ROI.
        master[4:8, 4:8] = base[4:8, 4:8]

        rois = [
            {"id": "top_left_hw", "kind": "hardware", "policy": "preserve", "override": None, "rect": [0, 0, 24, 24]},
            {"id": "shifted_seam", "kind": "seam", "policy": "preserve", "override": None, "rect": [8, 10, 48, 56]},
            {"id": "unlocked_fab", "kind": "fabric", "policy": "texture_allowed", "override": None, "rect": [12, 16, 52, 60]},
            {"id": "bottom_hw", "kind": "hardware", "policy": "preserve", "override": None, "rect": [w - 20, h - 22, 20, 22]},
        ]
        # Also exercise strip-spanning lock split (first strip unlocked, second strip locked) + flat ROI.
        flat_base = np.full((64, 64, 3), 128, dtype=np.uint8)
        flat_cand = flat_base.copy()
        flat_rois = [{"id": "flat_hw", "kind": "hardware", "policy": "preserve", "override": None, "rect": [0, 0, 64, 64]}]

        with patch.object(roi_protection, "_ROI_SCREEN_STRIP_THRESHOLD", 10**9):
            ref_drift = roi_protection.screen_internal_drift(
                base, cand, rois=rois, master=master, include_drift_guard_mask=False
            )
            ref_flat = roi_protection.screen_internal_drift(
                flat_base, flat_cand, rois=flat_rois, include_drift_guard_mask=False
            )
            ref_f4 = measure_fabric_hardware_faithfulness(cand, base, rois=rois, master_rgb=master)

        orig_make_window = roi_protection._DriftImages.make_window
        with (
            patch.object(roi_protection, "_ROI_SCREEN_STRIP_THRESHOLD", 0),
            patch.object(roi_protection, "_DRIFT_STRIP_ROWS", 16),
            patch.object(
                roi_protection._DriftImages,
                "make_window",
                autospec=True,
                side_effect=orig_make_window,
            ) as spy_win,
        ):
            bnd_drift = roi_protection.screen_internal_drift(
                base, cand, rois=rois, master=master, include_drift_guard_mask=False
            )
            with patch.object(
                roi_protection, "_roi_cand_shift_means", side_effect=AssertionError("flat ROI must exit before shift mean enumeration")
            ):
                bnd_flat = roi_protection.screen_internal_drift(
                    flat_base, flat_cand, rois=flat_rois, search_radius=512, include_drift_guard_mask=False
                )
            self.assertEqual(bnd_drift, ref_drift)
            self.assertEqual(bnd_flat, ref_flat)
            # Floating-point measurements retain reference reduction semantics;
            # integer diff and lock aggregation alone remain strip-bounded.
            self.assertTrue(spy_win.called)

        # Verify _hardware_drift omits the unused drift_guard_mask allocation.
        with patch.object(material_metrics, "screen_internal_drift", wraps=roi_protection.screen_internal_drift) as spy_drift:
            with patch.object(roi_protection, "_ROI_SCREEN_STRIP_THRESHOLD", 0), patch.object(roi_protection, "_DRIFT_STRIP_ROWS", 16):
                bnd_f4 = measure_fabric_hardware_faithfulness(cand, base, rois=rois, master_rgb=master)
        self.assertEqual(bnd_f4, ref_f4)
        self.assertEqual(spy_drift.call_count, 1)
        self.assertIs(spy_drift.call_args.kwargs.get("include_drift_guard_mask"), False)


if __name__ == "__main__":
    unittest.main()
