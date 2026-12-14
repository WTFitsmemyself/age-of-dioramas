"""Tests for deterministic preview map generation."""

from pathlib import Path

import numpy as np

from aoe2previewz.models import MapSize, ObjectKind, TerrainKind
from aoe2previewz.rms.generator import generate_map_from_rms
from aoe2previewz.rms.parser import parse_rms_file

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "sample_maps"


def test_generate_arabia_deterministic() -> None:
    path = FIXTURES_DIR / "Arabia.rms"
    s1 = parse_rms_file(path, seed=123, map_size=MapSize.TINY, players=4)
    s2 = parse_rms_file(path, seed=123, map_size=MapSize.TINY, players=4)

    g1 = generate_map_from_rms(s1, map_size=MapSize.TINY, players=4, seed=123)
    g2 = generate_map_from_rms(s2, map_size=MapSize.TINY, players=4, seed=123)

    assert np.array_equal(g1.terrain, g2.terrain)
    assert np.array_equal(g1.elevation, g2.elevation)
    assert len(g1.player_starts) == 4
    assert g1.elevation.max() > 0.5


def test_generate_arena_has_walls() -> None:
    path = FIXTURES_DIR / "Arena.rms"
    script = parse_rms_file(path, seed=7, map_size=MapSize.TINY, players=2)
    grid = generate_map_from_rms(script, map_size=MapSize.TINY, players=2, seed=7)

    walls = [o for o in grid.objects if o.kind == ObjectKind.STONE_WALL]
    assert len(walls) > 20


def test_generate_islands_has_water_and_fish() -> None:
    path = FIXTURES_DIR / "Islands.rms"
    script = parse_rms_file(path, seed=11, map_size=MapSize.TINY, players=4)
    grid = generate_map_from_rms(script, map_size=MapSize.TINY, players=4, seed=11)

    stats = grid.summary_stats()
    assert float(stats["water_pct"]) > 25.0
    fish = [o for o in grid.objects if o.kind in (ObjectKind.FISH, ObjectKind.SHORE_FISH)]
    assert len(fish) > 5


def test_generate_gold_rush_has_center_desert_and_gold() -> None:
    path = FIXTURES_DIR / "Gold Rush.rms"
    script = parse_rms_file(path, seed=21, map_size=MapSize.TINY, players=4)
    grid = generate_map_from_rms(script, map_size=MapSize.TINY, players=4, seed=21)

    desert_count = int((grid.terrain == int(TerrainKind.DESERT)).sum())
    assert desert_count > 100
    gold_objs = [o for o in grid.objects if o.kind == ObjectKind.GOLD]
    assert len(gold_objs) > 20
