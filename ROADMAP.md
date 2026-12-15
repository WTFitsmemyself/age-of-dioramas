# Roadmap — Age of Dioramas

This living roadmap organizes upcoming milestones for **Age of Dioramas** (`aoe2previewz`). Each phase maps to a [GitHub Milestone](https://github.com/jtdevos/age-of-dioramas/milestones) and concrete, scoped [GitHub Issues](https://github.com/jtdevos/age-of-dioramas/issues) ready for human and AI agent contributors. See [`AGENTS.md`](AGENTS.md) for architecture boundaries and contribution rules.

---

## v0.1 — Foundation *(Shipped)*
- Deterministic RMS preprocessor, parser, and preview map generator (tested across 196 official macOS Steam maps)
- Three stylized renderers: **Diorama**, **Parchment Atlas**, and **Tactical Overview**
- Rich + Typer CLI with automatic macOS Steam / CrossOver / Whisky discovery
- Native macOS SwiftUI app (`AoE2PreviewzApp`) with live style switching, seed rerolling, and PNG export

---

## v0.2 — Polish, Visual Craft & Derivatives *(Milestone 1)*
Focus: High-impact visual upgrades, faster iteration on random maps, and multi-variant previews.
- **#1** — Diorama props: render Castles, Watch Towers, Houses, Mills, wildlife & stylized roads
- **#2** — Visual polish: anti-aliased terrain blending, water depth caustics & directional cast shadows
- **#3** — Seed history, quick-regenerate (`⌘R`) & favorite seeds per map
- **#4** — Multi-derivative contact sheet & matrix generator (seeds × player counts × map sizes)
- **#5** — macOS App: interactive pan/zoom, `⌘C` copy-to-clipboard, drag-out PNG & `.app` bundle script
- **#6** — RMS Engine: parenthesized math evaluator & additional official DE directives

**Fixes:**
- **#24** — Sample maps lose all resources when AoE2:DE is installed (real `GeneratingObjects.inc` shadows the built-in stand-in)
- **#25** — Official maps render without sheep, hunt, boar & wolves (DE generic object names like `HERDABLE_A` unresolved)
- **#26** — `uv run pytest` fails on a fresh clone: move pytest to a uv dependency group

---

## v0.3 — Infographic Mode & Extra Map Formats *(Milestone 2)*
Focus: Turning previews into rich lobby guides and supporting scenarios, replays, and community mods.
- **#7** — Map knowledge base schema & curated metadata for popular official maps
- **#8** — Infographic Mode renderer (`--style infographic`) with stats, civ picks & strategy card
- **#9** — macOS App: toggleable Infographic Inspector drawer with civs & strategy tips
- **#10** — Support `.aoe2scenario` files for custom scenario & campaign map previews
- **#11** — Support `.aoe2record` replay files to render exact played-match dioramas
- **#12** — Auto-discover subscribed Steam Workshop & local custom mod maps

---

## v0.4 — Local Game Assets & Living Animated Dioramas *(Milestone 3)*
Focus: Bringing dioramas to life using optional local Steam assets and seamless looping animations.
- **#13** — Local AoE2:DE asset reader for `.sld`/`.smx` sprites and terrain textures
- **#14** — Sprite-overlay diorama mode using local AoE2:DE graphical assets
- **#15** — Animated diorama exporter (GIF / APNG / MP4) with animated game assets & water shimmer
- **#16** — macOS App: live animated diorama playback & GIF/MP4 export

---

## v0.5 — True 3D Rendering & Interactive Viewport *(Milestone 4)*
Focus: Stepping beyond 2.5D isometric rasterization into real 3D geometry, lighting, and CI visual protection.
- **#17** — 3D heightfield mesh exporter (glTF / `.glb` & `.usdz`) with cutaway plinth and props
- **#18** — GPU-accelerated 3D diorama renderer with real shadows, ambient occlusion & tilt-shift DoF
- **#19** — macOS App: interactive 3D orbitable diorama viewport (SceneKit / RealityKit)
- **#20** — Visual regression test suite & performance budget checks in CI
