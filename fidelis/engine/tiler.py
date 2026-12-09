"""Closed-Form MultiDiffusion Tiled Latent and Pixel Solver for Fidelis.

Implements Bar-Tal et al. (ICML 2023) closed-form least-squares fusion across
overlapping tiles with 2D Gaussian feathering and tiled VAE reconstruction,
enabling seamless upscaling up to 32,000x32,000 px without boundary seams.
"""

import tempfile
from collections.abc import Callable
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from fidelis.postprocess.regions import alloc_array_buffer

_MEMMAP_PIXEL_THRESHOLD = 16_000_000
_NORMALIZE_STRIP_ROWS = 256


@contextmanager
def _mapped_rows(path: Path, dtype: np.dtype, shape: tuple[int, ...], start: int, stop: int, *, mode: str = "r+"):
    """Map only a row slice of a flat C-order backing file, then close its mapping."""
    row_elems = 1
    for dim in shape[1:]:
        row_elems *= dim
    rows = np.memmap(
        path,
        dtype=dtype,
        mode=mode,
        offset=start * row_elems * dtype.itemsize,
        shape=(stop - start, *shape[1:]),
    )
    try:
        yield rows
    finally:
        rows._mmap.close()


def pad_to_multiple(dim: int, multiple: int = 8) -> int:
    """Align dimension to exact multiple (e.g. multiple of 8 or 16)."""
    return ((dim + multiple - 1) // multiple) * multiple


def generate_gaussian_weights(tile_h: int, tile_w: int, sigma_scale: float = 0.25) -> np.ndarray:
    """Generate 2D spatial Gaussian feathering weight matrix W_i."""
    y = np.linspace(-1, 1, tile_h)
    x = np.linspace(-1, 1, tile_w)
    xx, yy = np.meshgrid(x, y)
    d2 = (xx / (2 * sigma_scale)) ** 2 + (yy / (2 * sigma_scale)) ** 2
    weights = np.exp(-0.5 * d2)
    # Avoid zero at boundary
    weights = np.maximum(weights, 1e-4)
    return weights.astype(np.float32)


def generate_cosine_weights(
    tile_h: int,
    tile_w: int,
    overlap_h: int,
    overlap_w: int,
    fade_top: bool = True,
    fade_bottom: bool = True,
    fade_left: bool = True,
    fade_right: bool = True,
) -> np.ndarray:
    """Generate strictly positive cosine weights, tapering only requested sides.

    The outer image boundary must never receive zero weight: it has no adjacent
    tile to contribute to the normalized blend.
    """
    if tile_h < 1 or tile_w < 1:
        raise ValueError("Tile dimensions must be positive")
    overlap_h = min(max(overlap_h, 0), tile_h)
    overlap_w = min(max(overlap_w, 0), tile_w)

    weight_y = np.ones(tile_h, dtype=np.float32)
    if overlap_h > 0:
        # Interior samples avoid exact zeros, including on very small tiles.
        ramp = 0.5 * (1 - np.cos(np.linspace(0, np.pi, overlap_h + 2)[1:-1]))
        if fade_top:
            weight_y[:overlap_h] = np.minimum(weight_y[:overlap_h], ramp)
        if fade_bottom:
            weight_y[-overlap_h:] = np.minimum(weight_y[-overlap_h:], ramp[::-1])

    weight_x = np.ones(tile_w, dtype=np.float32)
    if overlap_w > 0:
        ramp = 0.5 * (1 - np.cos(np.linspace(0, np.pi, overlap_w + 2)[1:-1]))
        if fade_left:
            weight_x[:overlap_w] = np.minimum(weight_x[:overlap_w], ramp)
        if fade_right:
            weight_x[-overlap_w:] = np.minimum(weight_x[-overlap_w:], ramp[::-1])

    return np.outer(weight_y, weight_x)


class MultiDiffusionTiler:
    """Closed-form MultiDiffusion tiled canvas orchestrator."""

    def __init__(
        self,
        tile_size: int = 1024,
        overlap: int = 64,
        scale: int = 4,
        weight_type: str = "gaussian"
    ):
        if any(isinstance(v, bool) or not isinstance(v, int) for v in (tile_size, overlap, scale)):
            raise ValueError("tile_size, overlap, and scale must be integers")
        if scale < 1 or tile_size < scale:
            raise ValueError("tile_size must be at least scale, and scale must be positive")
        if not 0 <= overlap < tile_size:
            raise ValueError("overlap must be nonnegative and smaller than tile_size")
        if weight_type not in ("gaussian", "cosine"):
            raise ValueError("weight_type must be 'gaussian' or 'cosine'")
        self.tile_size = tile_size
        self.overlap = overlap
        self.scale = scale
        self.weight_type = weight_type

    def compute_tile_grid(self, height: int, width: int) -> list[tuple[int, int, int, int]]:
        """Compute tile bounding boxes (y1, y2, x1, x2) covering canvas with overlap."""
        stride = self.tile_size - self.overlap
        tiles = []

        y = 0
        while y < height:
            y2 = min(y + self.tile_size, height)
            y1 = max(0, y2 - self.tile_size)
            x = 0
            while x < width:
                x2 = min(x + self.tile_size, width)
                x1 = max(0, x2 - self.tile_size)
                tiles.append((y1, y2, x1, x2))
                if x2 >= width:
                    break
                x += stride
            if y2 >= height:
                break
            y += stride

        return tiles

    def process(
        self,
        image: np.ndarray,
        tile_fn: Callable[[np.ndarray], np.ndarray],
        progress_callback: Callable[[float], None] = None,
        *,
        out: np.ndarray | None = None,
    ) -> np.ndarray:
        """Execute closed-form MultiDiffusion weighted fusion across tiles.

        Args:
            image: Input image array of shape (H, W, C).
            tile_fn: Callable taking tile (h, w, C) and returning upscaled (h*scale, w*scale, C).
            progress_callback: Optional progress reporter (0.0 to 1.0).

        Returns:
            Seamless high-resolution reconstructed array of shape (H*scale, W*scale, C).
        """
        if not isinstance(image, np.ndarray) or image.ndim not in (2, 3):
            raise ValueError("image must be a 2D or 3D numpy array")
        if image.shape[0] < 1 or image.shape[1] < 1 or (image.ndim == 3 and image.shape[2] < 1):
            raise ValueError("image dimensions must be nonempty")
        in_h, in_w = image.shape[:2]
        out_h = in_h * self.scale
        out_w = in_w * self.scale
        channels = image.shape[2] if image.ndim == 3 else 1

        # Tile size in input space
        in_tile_size = self.tile_size // self.scale
        in_overlap = min(self.overlap // self.scale, in_tile_size - 1)

        tiles = self.compute_tile_grid_custom(in_h, in_w, in_tile_size, in_overlap)
        use_memmap = (out_h * out_w) > _MEMMAP_PIXEL_THRESHOLD
        canvas_shape = (out_h, out_w, channels)
        weights_shape = (out_h, out_w, 1)
        target_dtype = np.dtype(np.uint8 if image.dtype == np.uint8 else np.float32)
        target_out = self._resolve_target_out(
            out,
            image_ndim=image.ndim,
            channels=channels,
            out_shape=(out_h, out_w),
            target_dtype=target_dtype,
        )

        if not use_memmap:
            global_canvas = np.zeros(canvas_shape, dtype=np.float32)
            global_weights = np.zeros(weights_shape, dtype=np.float32)
            self._accumulate_all_tiles(
                image,
                tiles,
                tile_fn=tile_fn,
                progress_callback=progress_callback,
                add_fn=lambda oy1, oy2, ox1, ox2, weighted_tile, w_mat: (
                    global_canvas[oy1:oy2, ox1:ox2].__iadd__(weighted_tile),
                    global_weights[oy1:oy2, ox1:ox2].__iadd__(w_mat),
                ),
            )
            output = self._normalize_output(
                canvas_shape=canvas_shape,
                out_dtype=image.dtype,
                read_strip=lambda y0, y1: (global_canvas[y0:y1], global_weights[y0:y1]),
                out=target_out,
            )
        else:
            f32 = np.dtype(np.float32)
            with tempfile.TemporaryDirectory(prefix="fidelis-tiler-") as tmpdir:
                canvas_path = Path(tmpdir) / "canvas.dat"
                weights_path = Path(tmpdir) / "weights.dat"
                with canvas_path.open("wb") as handle:
                    handle.truncate(out_h * out_w * channels * f32.itemsize)
                with weights_path.open("wb") as handle:
                    handle.truncate(out_h * out_w * f32.itemsize)

                def _add_memmap(oy1: int, oy2: int, ox1: int, ox2: int, weighted_tile: np.ndarray, w_mat: np.ndarray) -> None:
                    with (
                        _mapped_rows(canvas_path, f32, canvas_shape, oy1, oy2, mode="r+") as c_rows,
                        _mapped_rows(weights_path, f32, weights_shape, oy1, oy2, mode="r+") as w_rows,
                    ):
                        c_rows[:, ox1:ox2] += weighted_tile
                        w_rows[:, ox1:ox2] += w_mat

                self._accumulate_all_tiles(
                    image,
                    tiles,
                    tile_fn=tile_fn,
                    progress_callback=progress_callback,
                    add_fn=_add_memmap,
                )

                def _read_memmap_strip(y0: int, y1: int) -> tuple[np.ndarray, np.ndarray]:
                    with (
                        _mapped_rows(canvas_path, f32, canvas_shape, y0, y1, mode="r") as c_rows,
                        _mapped_rows(weights_path, f32, weights_shape, y0, y1, mode="r") as w_rows,
                    ):
                        return np.array(c_rows, copy=True), np.array(w_rows, copy=True)

                output = self._normalize_output(
                    canvas_shape=canvas_shape,
                    out_dtype=image.dtype,
                    read_strip=_read_memmap_strip,
                    out=target_out,
                )

        if channels == 1 and output.ndim == 3 and output.shape[2] == 1:
            output = output.squeeze(axis=2)

        return output

    @staticmethod
    def _prepare_tile_output(
        raw_tile: object,
        expected_shape: tuple[int, int, int],
        tile_number: int,
    ) -> np.ndarray:
        tile_out = np.asarray(raw_tile)
        if tile_out.ndim == 2:
            tile_out = tile_out[..., np.newaxis]
        if tile_out.shape != expected_shape:
            raise ValueError(
                f"Tile {tile_number} returned shape {tile_out.shape}, expected {expected_shape}"
            )
        if not (
            np.issubdtype(tile_out.dtype, np.integer)
            or np.issubdtype(tile_out.dtype, np.floating)
        ) or not np.all(np.isfinite(tile_out)):
            raise ValueError(f"Tile {tile_number} returned non-finite or non-numeric pixels")
        return tile_out.astype(np.float32)

    def _tile_weight_matrix(
        self,
        box: tuple[int, int, int, int],
        in_shape: tuple[int, int],
        overlap_px: int,
        tile_hw: tuple[int, int],
    ) -> np.ndarray:
        iy1, iy2, ix1, ix2 = box
        in_h, in_w = in_shape
        th, tw = tile_hw
        if self.weight_type == "gaussian":
            return generate_gaussian_weights(th, tw)[..., np.newaxis]
        return generate_cosine_weights(
            th,
            tw,
            overlap_px,
            overlap_px,
            fade_top=iy1 > 0,
            fade_bottom=iy2 < in_h,
            fade_left=ix1 > 0,
            fade_right=ix2 < in_w,
        )[..., np.newaxis]

    def _accumulate_all_tiles(
        self,
        image: np.ndarray,
        tiles: list[tuple[int, int, int, int]],
        *,
        tile_fn: Callable[[np.ndarray], np.ndarray],
        progress_callback: Callable[[float], None] | None,
        add_fn: Callable[[int, int, int, int, np.ndarray, np.ndarray], object],
    ) -> None:
        in_h, in_w = image.shape[:2]
        channels = image.shape[2] if image.ndim == 3 else 1
        in_tile_size = self.tile_size // self.scale
        overlap_px = min(self.overlap // self.scale, in_tile_size - 1) * self.scale
        total_tiles = len(tiles)
        for idx, box in enumerate(tiles):
            iy1, iy2, ix1, ix2 = box
            expected_shape = ((iy2 - iy1) * self.scale, (ix2 - ix1) * self.scale, channels)
            tile_out = self._prepare_tile_output(
                tile_fn(image[iy1:iy2, ix1:ix2]),
                expected_shape,
                idx + 1,
            )
            th, tw = tile_out.shape[:2]
            w_mat = self._tile_weight_matrix(box, (in_h, in_w), overlap_px, (th, tw))
            oy1, ox1 = iy1 * self.scale, ix1 * self.scale
            add_fn(oy1, oy1 + th, ox1, ox1 + tw, tile_out * w_mat, w_mat)
            if progress_callback:
                progress_callback((idx + 1) / total_tiles)

    @staticmethod
    def _resolve_target_out(
        out: np.ndarray | None,
        *,
        image_ndim: int,
        channels: int,
        out_shape: tuple[int, int],
        target_dtype: np.dtype,
    ) -> np.ndarray | None:
        if out is None:
            return None
        canvas_shape = (*out_shape, channels)
        if channels == 1 and image_ndim == 2 and out.shape == out_shape:
            target_out = out[..., np.newaxis]
        elif out.shape == canvas_shape:
            target_out = out
        else:
            raise ValueError(f"out shape {out.shape} does not match expected {canvas_shape}")
        if target_out.dtype != target_dtype or not target_out.flags.writeable:
            raise ValueError(f"out must be a writable {target_dtype} array")
        return target_out

    @staticmethod
    def _normalize_output(
        *,
        canvas_shape: tuple[int, int, int],
        out_dtype: np.dtype,
        read_strip: Callable[[int, int], tuple[np.ndarray, np.ndarray]],
        out: np.ndarray | None = None,
    ) -> np.ndarray:
        out_h = canvas_shape[0]
        is_uint8 = out_dtype == np.uint8
        target_dtype = np.uint8 if is_uint8 else np.float32
        output = (
            out
            if out is not None
            else alloc_array_buffer(canvas_shape, target_dtype, memmap_threshold=_MEMMAP_PIXEL_THRESHOLD)
        )
        half = np.float32(0.5)
        for y0 in range(0, out_h, _NORMALIZE_STRIP_ROWS):
            y1 = min(out_h, y0 + _NORMALIZE_STRIP_ROWS)
            c_strip, w_strip = read_strip(y0, y1)
            if np.any(w_strip <= 0):
                raise RuntimeError("Tiling left uncovered output pixels")
            norm = c_strip / w_strip
            if is_uint8:
                output[y0:y1] = np.clip(norm + half, 0, 255).astype(np.uint8)
            else:
                output[y0:y1] = norm
        return output

    @staticmethod
    def compute_tile_grid_custom(h: int, w: int, size: int, overlap: int) -> list[tuple[int, int, int, int]]:
        if h < 1 or w < 1 or size < 1 or not 0 <= overlap < size:
            raise ValueError("Invalid canvas dimensions, tile size, or overlap")
        stride = size - overlap
        tiles = []
        y = 0
        while y < h:
            y2 = min(y + size, h)
            y1 = max(0, y2 - size)
            x = 0
            while x < w:
                x2 = min(x + size, w)
                x1 = max(0, x2 - size)
                tiles.append((y1, y2, x1, x2))
                if x2 >= w:
                    break
                x += stride
            if y2 >= h:
                break
            y += stride
        return tiles
