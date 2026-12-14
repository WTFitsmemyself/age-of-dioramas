"""High-contrast dark-mode tactical strategic overview renderer."""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from aoe2previewz.models import MapGrid, ObjectKind, RenderConfig, TerrainKind
from aoe2previewz.render.palettes import (
    TACTICAL_TERRAIN_RGB,
    build_palette_lut,
    load_font,
    player_color,
    resize_float_bilinear,
)


def render_tactical(grid: MapGrid, config: RenderConfig) -> Image.Image:
    """Render a crisp, high-contrast tactical map overview for competitive readability."""
    width, height = config.width, config.height
    canvas = Image.new("RGB", (width, height), (14, 18, 24))

    size = grid.size
    usable_w = width * 0.84
    usable_h = height * 0.78
    half_w = min(usable_w / (2.0 * size), (usable_h / (2.0 * size)) * 1.9)
    half_h = half_w * 0.52
    origin_x = width * 0.5
    origin_y = (height - 2.0 * size * half_h) * 0.5

    def proj(tx: float, ty: float) -> tuple[float, float]:
        return origin_x + (tx - ty) * half_w, origin_y + (tx + ty) * half_h

    res = min(560, max(360, size * 3))
    lut = build_palette_lut(TACTICAL_TERRAIN_RGB)
    t_hi = np.asarray(
        Image.fromarray(grid.terrain, mode="L").resize((res, res), resample=Image.Resampling.NEAREST),
        dtype=np.uint8,
    )
    e_hi = resize_float_bilinear(grid.elevation, res)
    rgb = lut[t_hi].copy()

    # Subtle elevation brightness & crisp contour rings
    rgb += e_hi[..., None] * 7.5
    contour_bands = np.floor(e_hi).astype(np.int32)
    gx_c = np.abs(np.diff(contour_bands, axis=1, prepend=contour_bands[:, :1]))
    gy_c = np.abs(np.diff(contour_bands, axis=0, prepend=contour_bands[:1, :]))
    contour = ((gx_c > 0) | (gy_c > 0)) & (e_hi > 0.5)
    rgb[contour] = np.clip(rgb[contour] + 42.0, 0, 255)

    rgb_u8 = np.clip(rgb, 0, 255).astype(np.uint8)
    canvas_arr = np.asarray(canvas).copy()
    scale = size / float(res)
    tx_vals = np.arange(res, dtype=np.float32) * scale

    for iy in range(res):
        ty = iy * scale
        sx = np.rint(origin_x + (tx_vals - ty) * half_w).astype(np.int32)
        sy = np.rint(origin_y + (tx_vals + ty) * half_h).astype(np.int32)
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

    # Crisp tactical grid border
    corners = [proj(0, 0), proj(size, 0), proj(size, size), proj(0, size)]
    draw.polygon(corners, outline=(72, 108, 132, 220), width=2)

    # Cliffs
    for cliff in grid.cliffs:
        pts = [proj(x, y) for x, y in cliff.points]
        if len(pts) >= 2:
            draw.line(pts, fill=(198, 162, 118, 225), width=4)

    # Luminous resource markers
    for obj in grid.objects:
        sx, sy = proj(obj.x, obj.y)
        if obj.kind == ObjectKind.GOLD and config.show_resources:
            draw.ellipse([sx - 3.5, sy - 3.5, sx + 3.5, sy + 3.5], fill=(255, 208, 48, 245))
        elif obj.kind == ObjectKind.STONE and config.show_resources:
            draw.ellipse([sx - 3.2, sy - 3.2, sx + 3.2, sy + 3.2], fill=(208, 218, 232, 235))
        elif obj.kind == ObjectKind.FORAGE and config.show_resources:
            draw.ellipse([sx - 2.6, sy - 2.6, sx + 2.6, sy + 2.6], fill=(238, 64, 92, 235))
        elif obj.kind == ObjectKind.RELIC and config.show_resources:
            draw.polygon([(sx, sy - 7), (sx + 6, sy), (sx, sy + 7), (sx - 6, sy)], fill=(255, 244, 142, 255), outline=(255, 192, 32, 255))
        elif obj.kind in (ObjectKind.STONE_WALL, ObjectKind.PALISADE_WALL):
            draw.rectangle([sx - 2, sy - 2, sx + 2, sy + 2], fill=(226, 232, 240, 230))

    # Player spawn rings & badges
    bfont = load_font(13, serif=False, bold=True)
    for ps in grid.player_starts:
        sx, sy = proj(ps.x, ps.y)
        pcol = player_color(ps.player_id)
        ring_rx = half_w * 12.0
        ring_ry = half_h * 12.0
        draw.ellipse([sx - ring_rx, sy - ring_ry, sx + ring_rx, sy + ring_ry], outline=(*pcol, 145), width=2)
        draw.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(*pcol, 245), outline=(255, 255, 255, 245), width=2)
        if config.show_player_badges:
            draw.text((sx - 8, sy - 26), f"P{ps.player_id}", fill=(240, 246, 252, 255), font=bfont)

    if config.show_title_card:
        tfont = load_font(30, serif=False, bold=True)
        sfont = load_font(14, serif=False, bold=False)
        stats = grid.summary_stats()
        draw.text((34, 28), grid.name.upper(), fill=(236, 244, 252, 255), font=tfont)
        draw.text(
            (34, 66),
            f"TACTICAL OVERVIEW  •  {grid.players}P  •  {grid.size}×{grid.size}  •  SEED {grid.seed}  •  "
            f"WATER {stats['water_pct']}%  •  FOREST {stats['forest_pct']}%",
            fill=(140, 168, 192, 235),
            font=sfont,
        )

    canvas.paste(overlay, (0, 0), overlay)
    return canvas
