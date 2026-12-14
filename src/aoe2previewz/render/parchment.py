"""Whimsical hand-inked vintage parchment atlas renderer for AoE2:DE map previews."""

from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from aoe2previewz.models import MapGrid, ObjectKind, RenderConfig, TerrainKind
from aoe2previewz.render.palettes import (
    PARCHMENT_TERRAIN_RGB,
    build_palette_lut,
    load_font,
    player_color,
    resize_float_bilinear,
)


def _make_parchment_paper(width: int, height: int, seed: int) -> np.ndarray:
    """Generate warm aged parchment paper with subtle fiber grain and vignette."""
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (xx / width - 0.5) * 2.0
    ny = (yy / height - 0.5) * 2.0
    vignette = np.clip(np.sqrt(nx * nx + ny * ny) / 1.42, 0.0, 1.0) ** 1.65

    base = np.array([234.0, 220.0, 188.0], dtype=np.float32)
    edge = np.array([196.0, 174.0, 134.0], dtype=np.float32)
    paper = base * (1.0 - vignette[..., None]) + edge * vignette[..., None]

    rng = np.random.default_rng(seed + 4242)
    grain = (rng.random((height, width), dtype=np.float32) - 0.5) * 14.0
    paper += grain[..., None]
    return np.clip(paper, 0, 255).astype(np.uint8)


def _draw_compass_rose(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float) -> None:
    ink = (76, 54, 34, 215)
    gold = (182, 138, 56, 225)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=2)
    draw.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78], outline=ink, width=1)
    for i in range(8):
        ang = i * math.pi / 4.0
        length = r * (1.15 if i % 2 == 0 else 0.72)
        side = r * (0.18 if i % 2 == 0 else 0.11)
        tip = (cx + math.sin(ang) * length, cy - math.cos(ang) * length)
        left = (cx + math.sin(ang - math.pi / 2) * side, cy - math.cos(ang - math.pi / 2) * side)
        right = (cx + math.sin(ang + math.pi / 2) * side, cy - math.cos(ang + math.pi / 2) * side)
        draw.polygon([(cx, cy), left, tip], fill=ink)
        draw.polygon([(cx, cy), tip, right], fill=gold)
    font = load_font(15, serif=True, bold=True)
    draw.text((cx - 6, cy - r * 1.48), "N", fill=ink, font=font)


def render_parchment(grid: MapGrid, config: RenderConfig) -> Image.Image:
    """Render a vintage hand-inked cartographer's parchment map preview."""
    width, height = config.width, config.height
    paper = _make_parchment_paper(width, height, grid.seed)
    canvas = Image.fromarray(paper, mode="RGB")

    # Isometric diamond projection (slightly flatter, classic atlas view)
    size = grid.size
    usable_w = width * 0.80
    usable_h = height * 0.74
    half_w = min(usable_w / (2.0 * size), (usable_h / (2.0 * size)) * 1.75)
    half_h = half_w * 0.56
    elev_scale = half_h * 0.9
    origin_x = width * 0.5
    origin_y = (height - 2.0 * size * half_h) * 0.5

    def proj(tx: float, ty: float, h: float = 0.0) -> tuple[float, float]:
        return (
            origin_x + (tx - ty) * half_w,
            origin_y + (tx + ty) * half_h - h * elev_scale,
        )

    # Upsampled terrain with sepia coastline ink & topographic contour lines
    res = min(560, max(360, size * 3))
    lut = build_palette_lut(PARCHMENT_TERRAIN_RGB)
    t_hi = np.asarray(
        Image.fromarray(grid.terrain, mode="L").resize((res, res), resample=Image.Resampling.NEAREST),
        dtype=np.uint8,
    )
    e_hi = resize_float_bilinear(grid.elevation, res)
    rgb = lut[t_hi].copy()

    # Soft watercolor wash blur
    rgb_soft = np.asarray(
        Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.6)),
        dtype=np.float32,
    )
    rgb = rgb * 0.45 + rgb_soft * 0.55

    # Inked sepia coastlines
    water_mask = np.isin(
        t_hi,
        [
            int(TerrainKind.WATER),
            int(TerrainKind.MED_WATER),
            int(TerrainKind.DEEP_WATER),
            int(TerrainKind.SHALLOW),
            int(TerrainKind.MANGROVE_SHALLOW),
        ],
    )
    if water_mask.any():
        w_blur = np.asarray(
            Image.fromarray((water_mask.astype(np.uint8) * 255), mode="L").filter(
                ImageFilter.GaussianBlur(radius=1.8)
            ),
            dtype=np.float32,
        ) / 255.0
        coast_line = (w_blur > 0.35) & (w_blur < 0.65)
        rgb[coast_line] = np.array([86.0, 62.0, 42.0], dtype=np.float32)

    # Topographic sepia elevation contour lines
    contour_bands = np.floor(e_hi * 1.15).astype(np.int32)
    gx_c = np.abs(np.diff(contour_bands, axis=1, prepend=contour_bands[:, :1]))
    gy_c = np.abs(np.diff(contour_bands, axis=0, prepend=contour_bands[:1, :]))
    contour = ((gx_c > 0) | (gy_c > 0)) & (~water_mask) & (e_hi > 0.4)
    rgb[contour] = rgb[contour] * 0.62 + np.array([82.0, 58.0, 36.0]) * 0.38

    rgb_u8 = np.clip(rgb, 0, 255).astype(np.uint8)
    canvas_arr = np.asarray(canvas).copy()
    scale = size / float(res)
    tx_vals = np.arange(res, dtype=np.float32) * scale

    for iy in range(res):
        ty = iy * scale
        sx = np.rint(origin_x + (tx_vals - ty) * half_w).astype(np.int32)
        sy = np.rint(origin_y + (tx_vals + ty) * half_h - e_hi[iy] * elev_scale).astype(np.int32)
        valid = (sx >= 1) & (sx < width - 2) & (sy >= 1) & (sy < height - 3)
        if not valid.any():
            continue
        sx_v, sy_v, c_v = sx[valid], sy[valid], rgb_u8[iy][valid]
        for dy in (0, 1):
            canvas_arr[sy_v + dy, sx_v] = c_v
            canvas_arr[sy_v + dy, sx_v + 1] = c_v

    canvas = Image.fromarray(canvas_arr, mode="RGB")
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Inked diamond border around the map
    corners = [proj(0, 0), proj(size, 0), proj(size, size), proj(0, size)]
    draw.polygon(corners, outline=(78, 56, 36, 220), width=3)

    # Inked miniature forest tufts
    rng = random.Random(grid.seed + 505)
    forest_ids = {
        int(TerrainKind.FOREST),
        int(TerrainKind.PINE_FOREST),
        int(TerrainKind.PALM_FOREST),
        int(TerrainKind.JUNGLE),
        int(TerrainKind.BAMBOO),
        int(TerrainKind.SNOW_FOREST),
        int(TerrainKind.ACACIA_FOREST),
        int(TerrainKind.MANGROVE_SHALLOW),
    }
    stride = 3 if size <= 180 else 4
    r_tree = max(3.0, half_w * 1.15)
    for ty in range(1, size - 1, stride):
        for tx in range(1, size - 1, stride):
            if int(grid.terrain[ty, tx]) in forest_ids:
                sx, sy = proj(tx + rng.uniform(-0.4, 0.4), ty + rng.uniform(-0.4, 0.4), float(grid.elevation[ty, tx]))
                draw.ellipse(
                    [sx - r_tree, sy - r_tree * 1.5, sx + r_tree, sy - r_tree * 0.1],
                    fill=(146, 152, 108, 195),
                    outline=(72, 54, 34, 210),
                    width=1,
                )

    # Inked cliffs
    for cliff in grid.cliffs:
        pts = [proj(x, y, float(grid.elevation[min(size - 1, int(y)), min(size - 1, int(x))])) for x, y in cliff.points]
        if len(pts) >= 2:
            draw.line(pts, fill=(84, 58, 36, 220), width=4)

    # Map objects in cartographic style
    for obj in grid.objects:
        ix = max(0, min(size - 1, int(round(obj.x))))
        iy = max(0, min(size - 1, int(round(obj.y))))
        sx, sy = proj(obj.x, obj.y, float(grid.elevation[iy, ix]))
        if obj.kind == ObjectKind.GOLD and config.show_resources:
            draw.polygon([(sx, sy - 5), (sx + 4, sy), (sx, sy + 4), (sx - 4, sy)], fill=(208, 156, 42, 235), outline=(88, 60, 20, 220))
        elif obj.kind == ObjectKind.STONE and config.show_resources:
            draw.rectangle([sx - 3, sy - 3, sx + 3, sy + 3], fill=(154, 150, 140, 230), outline=(74, 68, 60, 220))
        elif obj.kind == ObjectKind.RELIC and config.show_resources:
            draw.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(228, 184, 62, 240), outline=(92, 62, 22, 240), width=2)
        elif obj.kind in (ObjectKind.STONE_WALL, ObjectKind.PALISADE_WALL):
            draw.rectangle([sx - 2, sy - 2, sx + 2, sy + 2], fill=(96, 74, 52, 230))
        elif obj.kind == ObjectKind.TOWN_CENTER:
            pcol = player_color(obj.player_id)
            draw.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=(*pcol, 230), outline=(54, 38, 24, 245), width=2)

    if config.show_player_badges:
        bfont = load_font(13, serif=True, bold=True)
        for ps in grid.player_starts:
            ix = max(0, min(size - 1, int(round(ps.x))))
            iy = max(0, min(size - 1, int(round(ps.y))))
            sx, sy = proj(ps.x, ps.y, float(grid.elevation[iy, ix]))
            draw.text((sx + 11, sy - 8), f"P{ps.player_id}", fill=(58, 40, 24, 245), font=bfont)

    # Outer antique map frame & compass rose
    margin = 20
    draw.rectangle([margin, margin, width - margin, height - margin], outline=(86, 62, 38, 200), width=3)
    draw.rectangle([margin + 7, margin + 7, width - margin - 7, height - margin - 7], outline=(86, 62, 38, 125), width=1)
    _draw_compass_rose(draw, width - 92, 98, 40)

    if config.show_title_card:
        tfont = load_font(36, serif=True, bold=True)
        sfont = load_font(15, serif=True, bold=False)
        draw.text((46, height - 104), grid.name, fill=(58, 40, 24, 245), font=tfont)
        draw.text(
            (48, height - 60),
            f"{grid.players} Players  •  {grid.size}×{grid.size}  •  Seed {grid.seed}  •  Cartographer's Atlas",
            fill=(96, 72, 48, 225),
            font=sfont,
        )

    canvas.paste(overlay, (0, 0), overlay)
    return canvas
