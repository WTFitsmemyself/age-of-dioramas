# AoE2Previewz

A whimsical utility that generates high-resolution stylized **diorama**, **parchment atlas**, and **tactical** previews of Age of Empires II: Definitive Edition maps (`.rms` / `.rms2`).

## Architecture

- **Python Core & Fancy CLI (`src/aoe2previewz`)**: Parses AoE2:DE Random Map Scripts (`.rms`), deterministically generates a preview `MapGrid` (terrain, elevation, cliffs, connections, resources, player bases), and renders crisp high-DPI previews in three toggleable styles (`diorama`, `parchment`, `tactical`).
- **Steam Auto-Discovery**: Automatically scans macOS / CrossOver / Whisky / SteamCMD / custom AoE2:DE install locations for official and subscribed maps, with built-in sample maps so you can try it immediately.
- **Native macOS App (`macos/AoE2PreviewzApp`)**: A SwiftUI macOS app that browses discovered maps, toggles visual styles, rerolls seeds, adjusts player count & map size, and exports high-res PNGs via the Python engine.

## Quick Start

```bash
# Create environment and install
uv sync --python 3.12 --extra dev

# List discovered maps (or built-in samples)
uv run aoe2previewz list

# Render a high-res diorama preview
uv run aoe2previewz render arabia --style diorama --output out/arabia.png

# Build and launch the native macOS SwiftUI app
cd macos/AoE2PreviewzApp && swift run
```
