"""Tests for diorama, parchment, and tactical map renderers."""

from pathlib import Path

import numpy as np
import pytest

from aoe2previewz.models import MapSize, RenderConfig
from aoe2previewz.render import render_map
from aoe2previewz.rms import generate_map_from_rms, parse_rms_file

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "sample_maps"


@pytest.mark.parametrize("style", ["diorama", "parchment", "tactical"])
def test_render_styles(style: str) -> None:
    script = parse_rms_file(FIXTURES_DIR / "Arabia.rms", seed=42, map_size=MapSize.TINY, players=4)
    grid = generate_map_from_rms(script, map_size=MapSize.TINY, players=4, seed=42)
    img = render_map(grid, RenderConfig(style=style, width=800, height=520))  # type: ignore[arg-type]

    assert img.size == (800, 520)
    assert img.mode == "RGB"
    arr = np.asarray(img)
    # Ensure rendered output has meaningful visual variance (not blank/uniform)
    assert float(arr.std()) > 15.0


def test_render_islands_water_plinth() -> None:
    script = parse_rms_file(FIXTURES_DIR / "Islands.rms", seed=17, map_size=MapSize.TINY, players=4)
    grid = generate_map_from_rms(script, map_size=MapSize.TINY, players=4, seed=17)
    img = render_map(grid, RenderConfig(style="diorama", width=800, height=520))
    assert img.size == (800, 520)
