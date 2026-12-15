# AGENTS.md — Contributor & AI Agent Handbook

Welcome to **Age of Dioramas** (`aoe2previewz`). This guide defines architecture boundaries, coding standards, and verification steps so multiple human and AI contributors can collaborate cleanly without stepping on each other's toes.

## 1. Architecture Boundaries

Keep strict separation between layers:

- **Core Models (`src/aoe2previewz/models.py`)** — Pure dataclasses/enums (`MapGrid`, `TerrainKind`, `ObjectKind`, `RenderConfig`, `DiscoveredMap`). No I/O or rendering logic here.
- **RMS Engine (`src/aoe2previewz/rms/`)** — Parses `.rms`/`.rms2` scripts and generates deterministic `MapGrid` instances from `(script, map_size, players, seed)`. Never couple to Pillow or UI.
- **Renderers (`src/aoe2previewz/render/`)** — Pure functions `(MapGrid, RenderConfig) -> PIL.Image` (or animation/mesh exporters). All styles share `MapGrid` as their input contract.
- **CLI & Discovery (`src/aoe2previewz/cli.py`, `steam.py`)** — Rich + Typer CLI and local Steam/mod discovery. **Treat `--json` output schemas as stable public contracts** consumed by the macOS SwiftUI app.
- **Native macOS App (`macos/AoE2PreviewzApp/`)** — Thin SwiftUI shell invoking `aoe2previewz` via `EngineBridge.swift`. Do not duplicate map parsing or rendering logic in Swift (except future native 3D viewport rendering consuming exported data/meshes).

## 2. Hard Rules (Do Not Violate)

1. **Never commit copyrighted game assets.** Do not add official AoE2:DE `.rms`, `.sld`, `.smx`, `.dds`, or `.dat` files from Steam to this repository. Any tests or README showcase renders must use clean-room scripts in `fixtures/sample_maps/`.
2. **Never push directly to `main`.** Create one feature branch per issue (e.g., `feat/issue-4-contact-sheets`, `fix/issue-6-math-eval`) and open a Pull Request referencing `Closes #<number>`.
3. **Preserve deterministic seeding.** Given the same `(map, size, players, seed)`, generation and rendering must be reproducible.
4. **Keep previews fast.** Target `< 1.0s` for a standard 1600×1040 static preview render. Avoid un-capped Python pixel loops; vectorize with NumPy where possible.
5. **Do not break `--json` CLI contracts** without updating `macos/AoE2PreviewzApp/Sources/AoE2PreviewzApp/Models.swift` and `EngineBridge.swift` in the same PR.

## 3. Mandatory Verification Before Opening a PR

Run these checks locally and confirm they pass with zero warnings/errors:

```bash
# 1. Python unit tests
uv run pytest -v

# 2. Native macOS SwiftUI build (if macOS / Swift files touched)
cd macos/AoE2PreviewzApp && swift build
```

If your PR touches `src/aoe2previewz/render/` or `src/aoe2previewz/rms/`:
- Render at least 2 sample previews (e.g., `fixtures/sample_maps/Arabia.rms` and `fixtures/sample_maps/Islands.rms`) and visually inspect them.
- Include a short summary of visual changes (or before/after screenshots) in your PR description.

## 4. Working with GitHub Issues

- Pick issues labeled `agent-ready` that are not currently assigned or linked to an open PR.
- Keep PRs narrowly scoped to the issue's **Acceptance Criteria** and respect its **Non-Goals**.
- If you discover follow-up improvements while working, open a new issue rather than expanding the current PR.
