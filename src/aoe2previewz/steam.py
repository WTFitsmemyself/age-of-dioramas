"""Auto-discovery of Age of Empires II: Definitive Edition Steam installs and maps."""

from __future__ import annotations

import os
import re
from pathlib import Path

from aoe2previewz.models import DiscoveredMap

# Official Real World Map stems in AoE2:DE
_REAL_WORLD_KEYWORDS = {
    "iberia",
    "britain",
    "mideast",
    "texas",
    "italy",
    "caribbean",
    "france",
    "jutland",
    "nippon",
    "byzantium",
    "bohemia",
    "earth",
    "amazon",
    "madagascar",
    "west_africa",
    "horn_of_africa",
    "india",
    "indochina",
    "indonesia",
    "strait_of_malacca",
    "philippines",
    "antarctica",
    "aral_sea",
    "black_sea",
    "caucasus",
    "siberia",
}

_VDF_PATH_RE = re.compile(r'"path"\s+"([^"]+)"', re.IGNORECASE)


def slugify_map_name(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "map"


def pretty_map_name(stem: str) -> str:
    """Convert AoE2:DE RMS filenames (e.g., `rm_gold-rush` or `Black_Forest`) into clean titles."""
    cleaned = re.sub(r"^(rm_|rw_|ew_|dm_)", "", stem, flags=re.IGNORECASE)
    cleaned = cleaned.replace("_", " ").replace("-", " ").strip()
    return " ".join(w.capitalize() if not w.isupper() else w for w in cleaned.split()) or stem


def sample_maps_dir() -> Path:
    """Locate the built-in sample maps directory."""
    repo_root = Path(__file__).resolve().parent.parent.parent
    candidate = repo_root / "fixtures" / "sample_maps"
    if candidate.is_dir():
        return candidate
    return Path.cwd() / "fixtures" / "sample_maps"


def _candidate_aoe2de_roots(extra_dir: Path | None = None) -> list[tuple[Path, str]]:
    """Return candidate AoE2DE install root directories on macOS (and env overrides)."""
    candidates: list[tuple[Path, str]] = []
    home = Path.home()

    if extra_dir is not None:
        candidates.append((extra_dir.expanduser(), "custom"))

    env_dir = os.environ.get("AOE2DE_DIR")
    if env_dir:
        candidates.append((Path(env_dir).expanduser(), "env"))

    # Standard macOS Steam library
    steam_root = home / "Library" / "Application Support" / "Steam"
    candidates.append((steam_root / "steamapps" / "common" / "AoE2DE", "steam"))

    # Parse libraryfolders.vdf for secondary Steam libraries
    vdf = steam_root / "steamapps" / "libraryfolders.vdf"
    if vdf.is_file():
        try:
            text = vdf.read_text(encoding="utf-8", errors="replace")
            for match in _VDF_PATH_RE.findall(text):
                lib_path = Path(match.replace("\\\\", "/"))
                candidates.append((lib_path / "steamapps" / "common" / "AoE2DE", "steam-library"))
        except OSError:
            pass

    # CrossOver bottles on macOS
    crossover_bottles = home / "Library" / "Application Support" / "CrossOver" / "Bottles"
    if crossover_bottles.is_dir():
        for bottle in sorted(crossover_bottles.iterdir()):
            candidates.append(
                (
                    bottle / "drive_c" / "Program Files (x86)" / "Steam" / "steamapps" / "common" / "AoE2DE",
                    f"crossover:{bottle.name}",
                )
            )

    # Whisky bottles on macOS
    whisky_bottles = home / "Library" / "Containers" / "com.isaacmarovitz.Whisky" / "Bottles"
    if whisky_bottles.is_dir():
        for bottle in sorted(whisky_bottles.iterdir()):
            candidates.append(
                (
                    bottle / "drive_c" / "Program Files (x86)" / "Steam" / "steamapps" / "common" / "AoE2DE",
                    f"whisky:{bottle.name}",
                )
            )

    # Deduplicate preserving order
    seen: set[Path] = set()
    unique: list[tuple[Path, str]] = []
    for path, label in candidates:
        try:
            resolved = path.resolve()
        except OSError:
            resolved = path
        if resolved not in seen:
            seen.add(resolved)
            unique.append((path, label))
    return unique


def find_aoe2de_installs(extra_dir: Path | None = None) -> list[tuple[Path, str]]:
    """Return all existing AoE2:DE installation directories found on disk."""
    found: list[tuple[Path, str]] = []
    for root, label in _candidate_aoe2de_roots(extra_dir):
        if not root.is_dir():
            continue
        # Accept either the AoE2DE root or a directory containing .rms files directly
        rms_dir = root / "resources" / "_common" / "random-map-scripts"
        if rms_dir.is_dir() or any(root.glob("*.rms")) or any(root.glob("*.rms2")):
            found.append((root, label))
    return found


def get_include_dirs(extra_dir: Path | None = None) -> list[Path]:
    """Return directories to search for `#include_drs` / `#include` files."""
    dirs: list[Path] = []
    for root, _ in find_aoe2de_installs(extra_dir):
        for rel in [
            Path("resources/_common/random-map-scripts"),
            Path("resources/_common/drs/gamedata_x2"),
            Path("resources/_common/drs/gamedata_x1"),
        ]:
            cand = root / rel
            if cand.is_dir():
                dirs.append(cand)
    return dirs


def discover_maps(
    *,
    steam_dir: Path | None = None,
    include_samples: bool = True,
) -> list[DiscoveredMap]:
    """Discover all available AoE2:DE `.rms`/`.rms2` maps from Steam installs and built-in samples."""
    discovered: list[DiscoveredMap] = []
    seen_ids: set[str] = set()

    def _add_dir(directory: Path, source: str, default_category: str) -> None:
        if not directory.is_dir():
            return
        files = sorted(
            [p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in {".rms", ".rms2"}],
            key=lambda p: p.name.lower(),
        )
        for path in files:
            # Skip internal helper/include scripts if any
            if path.stem.lower().endswith("_inc") or path.stem.lower().startswith("include"):
                continue
            name = pretty_map_name(path.stem)
            slug = slugify_map_name(name)
            if slug in seen_ids:
                continue
            seen_ids.add(slug)

            category = default_category
            if default_category == "official":
                norm = path.stem.lower().replace("-", "_")
                if norm.startswith("rw_") or any(k in norm for k in _REAL_WORLD_KEYWORDS):
                    category = "real_world"

            discovered.append(
                DiscoveredMap(
                    id=slug,
                    name=name,
                    path=path,
                    category=category,  # type: ignore[arg-type]
                    source=source,
                    extension=path.suffix.lower(),
                )
            )

    # 1. Steam / CrossOver / Whisky / custom AoE2:DE installs (highest priority!)
    for root, label in find_aoe2de_installs(steam_dir):
        rms_dir = root / "resources" / "_common" / "random-map-scripts"
        if rms_dir.is_dir():
            _add_dir(rms_dir, source=label, default_category="official")
        else:
            _add_dir(root, source=label, default_category="custom")

    # 2. Built-in sample maps (so the utility works out-of-the-box before Steam finishes!)
    if include_samples:
        _add_dir(sample_maps_dir(), source="built-in", default_category="sample")

    return discovered


def resolve_map_query(
    query: str,
    *,
    steam_dir: Path | None = None,
) -> DiscoveredMap:
    """Resolve a map name, slug, or direct file path to a DiscoveredMap."""
    direct = Path(query).expanduser()
    if direct.is_file():
        name = pretty_map_name(direct.stem)
        return DiscoveredMap(
            id=slugify_map_name(name),
            name=name,
            path=direct.resolve(),
            category="custom",
            source="file",
            extension=direct.suffix.lower(),
        )

    maps = discover_maps(steam_dir=steam_dir, include_samples=True)
    target_slug = slugify_map_name(query)
    q_low = query.lower().strip()

    # Exact id or name match
    for m in maps:
        if m.id == target_slug or m.name.lower() == q_low:
            return m

    # Prefix / substring match
    for m in maps:
        if q_low in m.name.lower() or target_slug in m.id:
            return m

    available = ", ".join(m.id for m in maps[:10])
    raise FileNotFoundError(f"Map '{query}' not found. Available maps include: {available}")
