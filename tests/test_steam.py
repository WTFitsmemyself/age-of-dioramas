"""Tests for Steam auto-discovery and CLI commands."""

from pathlib import Path

from typer.testing import CliRunner

from aoe2previewz.cli import app
from aoe2previewz.steam import discover_maps, resolve_map_query

runner = CliRunner()


def test_discover_sample_maps() -> None:
    maps = discover_maps(include_samples=True)
    ids = {m.id for m in maps}
    assert {"arabia", "arena", "black-forest", "islands", "gold-rush"}.issubset(ids)


def test_discover_custom_steam_tree(tmp_path: Path) -> None:
    rms_dir = tmp_path / "resources" / "_common" / "random-map-scripts"
    rms_dir.mkdir(parents=True)
    (rms_dir / "rm_socotra.rms").write_text("<LAND_GENERATION>\nbase_terrain DESERT\n", encoding="utf-8")

    maps = discover_maps(steam_dir=tmp_path, include_samples=False)
    assert len(maps) == 1
    assert maps[0].id == "socotra"
    assert maps[0].name == "Socotra"
    assert maps[0].category == "official"


def test_cli_list_and_render(tmp_path: Path) -> None:
    res = runner.invoke(app, ["list", "--json"])
    assert res.exit_code == 0
    assert "arabia" in res.stdout

    out_png = tmp_path / "arabia_preview.png"
    res2 = runner.invoke(
        app,
        [
            "render",
            "arabia",
            "--style",
            "diorama",
            "--size",
            "tiny",
            "--width",
            "640",
            "--height",
            "420",
            "--output",
            str(out_png),
            "--json",
        ],
    )
    assert res2.exit_code == 0
    assert out_png.is_file()
    assert out_png.stat().st_size > 5_000


def test_resolve_map_query_fuzzy() -> None:
    m = resolve_map_query("gold rush")
    assert m.id == "gold-rush"
