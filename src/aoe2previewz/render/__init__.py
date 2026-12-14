"""Stylized map preview renderers (diorama, parchment, tactical)."""

from __future__ import annotations

from PIL import Image

from aoe2previewz.models import MapGrid, RenderConfig
from aoe2previewz.render.diorama import render_diorama
from aoe2previewz.render.parchment import render_parchment
from aoe2previewz.render.tactical import render_tactical


def render_map(grid: MapGrid, config: RenderConfig | None = None) -> Image.Image:
    """Render a MapGrid into a high-resolution PIL Image using the selected style."""
    cfg = config or RenderConfig()
    if cfg.style == "parchment":
        return render_parchment(grid, cfg)
    if cfg.style == "tactical":
        return render_tactical(grid, cfg)
    return render_diorama(grid, cfg)


__all__ = ["render_map", "render_diorama", "render_parchment", "render_tactical"]
