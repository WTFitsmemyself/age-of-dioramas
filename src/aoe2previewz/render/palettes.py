"""Color palettes, player colors, and font helpers for all preview styles."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import ImageFont

from aoe2previewz.models import TerrainKind

# Classic AoE2:DE 8-player colors (RGB)
PLAYER_COLORS: list[tuple[int, int, int]] = [
    (52, 128, 246),   # P1 Blue
    (232, 66, 66),    # P2 Red
    (46, 196, 86),    # P3 Green
    (246, 206, 52),   # P4 Yellow
    (44, 212, 216),   # P5 Teal
    (194, 78, 232),   # P6 Purple
    (168, 174, 184),  # P7 Gray
    (246, 140, 44),   # P8 Orange
]


def player_color(player_id: int | None) -> tuple[int, int, int]:
    if not player_id or player_id < 1:
        return (220, 215, 205)
    return PLAYER_COLORS[(player_id - 1) % len(PLAYER_COLORS)]


# Warm sunlit tabletop diorama palette
DIORAMA_TERRAIN_RGB: dict[TerrainKind, tuple[int, int, int]] = {
    TerrainKind.GRASS: (116, 166, 82),
    TerrainKind.GRASS_2: (102, 152, 74),
    TerrainKind.GRASS_3: (132, 172, 88),
    TerrainKind.GRASS_SNOW: (168, 192, 166),
    TerrainKind.DIRT: (178, 146, 102),
    TerrainKind.DIRT_2: (162, 134, 94),
    TerrainKind.DIRT_3: (148, 124, 92),
    TerrainKind.DESERT: (218, 186, 122),
    TerrainKind.SAND: (226, 200, 142),
    TerrainKind.SNOW: (234, 240, 246),
    TerrainKind.ICE: (184, 218, 236),
    TerrainKind.BEACH: (224, 204, 152),
    TerrainKind.SHALLOW: (84, 172, 182),
    TerrainKind.WATER: (44, 124, 168),
    TerrainKind.MED_WATER: (34, 102, 148),
    TerrainKind.DEEP_WATER: (24, 78, 124),
    TerrainKind.ROAD: (186, 162, 124),
    TerrainKind.ROAD_GRAVEL: (168, 154, 132),
    TerrainKind.LEAVES: (128, 144, 76),
    TerrainKind.SAVANNAH: (184, 164, 92),
    TerrainKind.MUD: (118, 110, 82),
    TerrainKind.ROCK: (136, 134, 130),
    TerrainKind.FOREST: (64, 112, 54),
    TerrainKind.PINE_FOREST: (52, 98, 56),
    TerrainKind.PALM_FOREST: (192, 168, 108),
    TerrainKind.JUNGLE: (48, 106, 56),
    TerrainKind.BAMBOO: (84, 136, 62),
    TerrainKind.SNOW_FOREST: (176, 196, 198),
    TerrainKind.ACACIA_FOREST: (170, 150, 88),
    TerrainKind.MANGROVE_SHALLOW: (68, 142, 138),
}

# Vintage hand-inked parchment atlas palette
PARCHMENT_TERRAIN_RGB: dict[TerrainKind, tuple[int, int, int]] = {
    TerrainKind.GRASS: (226, 212, 178),
    TerrainKind.GRASS_2: (218, 204, 168),
    TerrainKind.GRASS_3: (230, 216, 184),
    TerrainKind.GRASS_SNOW: (234, 228, 210),
    TerrainKind.DIRT: (212, 192, 154),
    TerrainKind.DIRT_2: (206, 186, 148),
    TerrainKind.DIRT_3: (198, 178, 142),
    TerrainKind.DESERT: (232, 208, 162),
    TerrainKind.SAND: (236, 214, 170),
    TerrainKind.SNOW: (242, 238, 226),
    TerrainKind.ICE: (214, 220, 216),
    TerrainKind.BEACH: (232, 216, 180),
    TerrainKind.SHALLOW: (186, 198, 192),
    TerrainKind.WATER: (166, 182, 180),
    TerrainKind.MED_WATER: (154, 172, 172),
    TerrainKind.DEEP_WATER: (142, 162, 164),
    TerrainKind.ROAD: (204, 180, 140),
    TerrainKind.ROAD_GRAVEL: (198, 176, 142),
    TerrainKind.LEAVES: (214, 200, 162),
    TerrainKind.SAVANNAH: (224, 204, 162),
    TerrainKind.MUD: (194, 180, 148),
    TerrainKind.ROCK: (184, 172, 152),
    TerrainKind.FOREST: (196, 188, 152),
    TerrainKind.PINE_FOREST: (190, 184, 148),
    TerrainKind.PALM_FOREST: (222, 200, 156),
    TerrainKind.JUNGLE: (188, 184, 146),
    TerrainKind.BAMBOO: (200, 192, 154),
    TerrainKind.SNOW_FOREST: (216, 214, 198),
    TerrainKind.ACACIA_FOREST: (216, 198, 156),
    TerrainKind.MANGROVE_SHALLOW: (180, 190, 174),
}

# Crisp dark-mode strategic tactical palette
TACTICAL_TERRAIN_RGB: dict[TerrainKind, tuple[int, int, int]] = {
    TerrainKind.GRASS: (54, 82, 62),
    TerrainKind.GRASS_2: (48, 76, 58),
    TerrainKind.GRASS_3: (60, 88, 66),
    TerrainKind.GRASS_SNOW: (92, 112, 114),
    TerrainKind.DIRT: (92, 80, 62),
    TerrainKind.DIRT_2: (84, 74, 58),
    TerrainKind.DIRT_3: (78, 70, 56),
    TerrainKind.DESERT: (126, 108, 74),
    TerrainKind.SAND: (134, 116, 82),
    TerrainKind.SNOW: (158, 172, 182),
    TerrainKind.ICE: (106, 142, 162),
    TerrainKind.BEACH: (124, 114, 86),
    TerrainKind.SHALLOW: (36, 94, 116),
    TerrainKind.WATER: (22, 62, 92),
    TerrainKind.MED_WATER: (18, 50, 78),
    TerrainKind.DEEP_WATER: (14, 38, 64),
    TerrainKind.ROAD: (116, 102, 82),
    TerrainKind.ROAD_GRAVEL: (102, 94, 82),
    TerrainKind.LEAVES: (64, 80, 54),
    TerrainKind.SAVANNAH: (104, 96, 62),
    TerrainKind.MUD: (68, 68, 56),
    TerrainKind.ROCK: (84, 88, 92),
    TerrainKind.FOREST: (28, 56, 38),
    TerrainKind.PINE_FOREST: (24, 50, 38),
    TerrainKind.PALM_FOREST: (92, 84, 52),
    TerrainKind.JUNGLE: (22, 54, 40),
    TerrainKind.BAMBOO: (38, 68, 42),
    TerrainKind.SNOW_FOREST: (98, 118, 126),
    TerrainKind.ACACIA_FOREST: (84, 80, 50),
    TerrainKind.MANGROVE_SHALLOW: (32, 74, 78),
}


def build_palette_lut(palette: dict[TerrainKind, tuple[int, int, int]]) -> np.ndarray:
    """Return a (32, 3) float32 RGB lookup table indexed by TerrainKind int value."""
    lut = np.zeros((32, 3), dtype=np.float32)
    default = palette[TerrainKind.GRASS]
    lut[:] = default
    for kind, rgb in palette.items():
        lut[int(kind)] = rgb
    return lut


def load_font(size: int, *, serif: bool = False, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a crisp macOS system font with graceful fallback to Pillow default."""
    if serif:
        candidates = [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Palatino.ttc",
            "/System/Library/Fonts/Times.ttc",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/SFNS.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
    for path_str in candidates:
        p = Path(path_str)
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def resize_float_bilinear(arr: np.ndarray, target_res: int) -> np.ndarray:
    """Pure-NumPy bilinear resize for a square float32 2D array (safe across all Pillow versions)."""
    src = np.asarray(arr, dtype=np.float32)
    h, w = src.shape
    coords_y = np.linspace(0.0, float(h - 1), target_res, dtype=np.float32)
    coords_x = np.linspace(0.0, float(w - 1), target_res, dtype=np.float32)

    iy0 = np.floor(coords_y).astype(np.int32)
    ix0 = np.floor(coords_x).astype(np.int32)
    iy1 = np.minimum(iy0 + 1, h - 1)
    ix1 = np.minimum(ix0 + 1, w - 1)

    fy = (coords_y - iy0)[:, None]
    fx = (coords_x - ix0)[None, :]

    c00 = src[iy0[:, None], ix0[None, :]]
    c01 = src[iy0[:, None], ix1[None, :]]
    c10 = src[iy1[:, None], ix0[None, :]]
    c11 = src[iy1[:, None], ix1[None, :]]

    top = c00 * (1.0 - fx) + c01 * fx
    bot = c10 * (1.0 - fx) + c11 * fx
    return (top * (1.0 - fy) + bot * fy).astype(np.float32)

