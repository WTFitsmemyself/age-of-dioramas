"""Tests for the AoE2:DE RMS preprocessor and parser."""

from pathlib import Path

from aoe2previewz.models import MapSize
from aoe2previewz.rms.parser import parse_rms_file, parse_rms_text

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "sample_maps"


def test_parse_conditionals_and_consts() -> None:
    src = """
    /* multi-line
       comment */
    #define WINTER_THEME
    if WINTER_THEME
      #const BASE_T SNOW
    else
      #const BASE_T DESERT
    endif

    <LAND_GENERATION>
    base_terrain BASE_T
    create_player_lands {
      terrain_type BASE_T
      land_percent 100
      base_size 10
    }
    """
    script = parse_rms_text(src, name="WinterTest", seed=1)
    assert script.base_terrain == "SNOW"
    assert len(script.land_blocks) == 1
    assert script.land_blocks[0].get_str("terrain_type") == "SNOW"
    assert script.land_blocks[0].get_int("land_percent") == 100


def test_parse_start_random_is_deterministic() -> None:
    src = """
    start_random
      percent_chance 50
        #const CHOICE GRASS
      percent_chance 50
        #const CHOICE DESERT
    end_random
    <LAND_GENERATION>
    base_terrain CHOICE
    """
    s1 = parse_rms_text(src, seed=99)
    s2 = parse_rms_text(src, seed=99)
    assert s1.base_terrain == s2.base_terrain
    assert s1.base_terrain in {"GRASS", "DESERT"}


def test_parse_all_sample_fixtures() -> None:
    rms_files = sorted(FIXTURES_DIR.glob("*.rms"))
    assert len(rms_files) >= 5
    for path in rms_files:
        script = parse_rms_file(path, seed=42, map_size=MapSize.TINY, players=4)
        assert len(script.land_blocks) >= 1
        assert len(script.object_blocks) >= 1
