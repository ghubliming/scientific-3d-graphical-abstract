# Scientific 3D Graphical Abstract Skill

> Build **publication-grade 3D isometric graphical abstracts** (IEEE, *Nature*, *Science Robotics*) as **pure programmatic vector SVG $\to$ true vector PDF**, with zero Blender/Illustrator licenses, zero raster AI artifacts, and zero external Python packages.

![3D Underwater AUV Graphical Abstract Example](examples/underwater_auv/preview.png)

## Why This Pipeline?

Instead of raster AI image generators (which garble math, break vector scaling, and look "AI-made") or heavy 3D GUI software, this skill guides any coding agent (or human author) through a reproducible **code-to-vector** pipeline:

1. **Parametric 3D Isometric Geometry in Python (`IsometricBox`) $\to$ Vector SVG:**
   - Projects normalized 3D coordinates $(u, v, z)$ onto a sculpted isometric workspace (tabletop plinth, subsea water column + seabed bathymetry, hardware testbed).
   - Achieves machined physical depth purely in vector SVG: 5-stop metallic cylindrical gradients, chamfered rims, elliptical floor ambient occlusion, frosted architectural glass exclusion barriers, elevated 3D splines casting ground shadows, and Leica-style brushed-platinum optical zoom loupes.
   - Composites real robot/hardware photos seamlessly via `mix-blend-mode: multiply` or white passe-partout gallery mats.
2. **True Publication Typography (`font-synthesis: none`):**
   - Automatically fetches and embeds official Tiro Typeworks **STIX Two Text** (`Regular/Medium/SemiBold/Bold/Italic/BoldItalic`), **STIX Two Math**, and **IBM Plex Sans** OTF fonts — genuine optical bold vectors and calligraphic math italics, zero browser faux-bolding.
3. **Exact Journal-Width Vector PDF Export + Print Readability Audit:**
   - Exports exact-size vector PDFs (e.g., IEEE two-column `figure*` = `7.16 in`, single-column = `3.5 in`) via headless Chrome/Edge (`--headless=new --no-pdf-header-footer --print-to-pdf`), rasterizes a 300-DPI PNG for visual inspection, and verifies printed font-size floors (`>= 4.3 pt`).

---

## Requirements

- **Python 3.9+** (standard library only — **no `pip install`**)
- **Google Chrome** or **Microsoft Edge** (used headlessly for SVG $\to$ vector PDF export)
- Optional: **`pdftoppm`** (Poppler / MiKTeX / TeX Live) for 300-DPI PNG previews (automatically falls back to Chromium screenshots if absent)

---

## Quick Start

### 1. Install as an Agent Skill (Antigravity / Claude Code / Codex / Cursor)

Copy `skills/scientific-3d-graphical-abstract/` into your workspace or global skills folder:

- **Antigravity:** `.agents/skills/scientific-3d-graphical-abstract/`
- **Claude Code:** `.claude/skills/scientific-3d-graphical-abstract/`
- **Codex:** `.codex/skills/scientific-3d-graphical-abstract/`

Then prompt your agent:

> *"Use the `scientific-3d-graphical-abstract` skill to design and build a 7.16 in IEEE two-column 3D graphical abstract for our paper. Include our core equations, 3D workspace scene, two optical zoom loupes, and our Table I plot. Audit the 300-DPI PNG and iterate until there are zero overlaps."*

### 2. Use in Any Web Chat (Claude / ChatGPT — Zero Install)

Attach [`SKILL.md`](skills/scientific-3d-graphical-abstract/SKILL.md), [`isometric_primitives.py`](skills/scientific-3d-graphical-abstract/templates/isometric_primitives.py), and [`build_underwater_example.py`](examples/underwater_auv/build_underwater_example.py) along with your paper abstract, ask the model to adapt the Python builder to your method, then run locally:

```bash
python skills/scientific-3d-graphical-abstract/scripts/fetch_elite_fonts.py --out ./fonts
python your_builder.py
python skills/scientific-3d-graphical-abstract/scripts/check_readability.py your_figure.svg --width-in 7.16
```

### 3. Run the Included 3D Examples

```bash
# Underwater AUV (3D water column + seabed + sonar swath + optical loupes)
python examples/underwater_auv/build_underwater_example.py

# Tabletop Robotics (3D machined optical breadboard + glass safety walls)
python examples/tabletop_robotics/build_tabletop_example.py
```

### 4. Include in Overleaf / LaTeX

Always upload the exported **vector `.pdf`** (not raw `.svg`, as `pdflatex`/Inkscape does not reliably render embedded base64 OTF fonts, `mix-blend-mode`, or SVG blur filters):

```latex
\begin{figure*}[t]
    \centering
    \includegraphics[width=\textwidth]{graphical_abstract.pdf}
    \caption{Overview of the proposed framework.}
    \label{fig:framework_overview}
\end{figure*}
```

---

## Repository Structure

```text
scientific-3d-graphical-abstract/
├── README.md
├── LICENSE
├── skills/scientific-3d-graphical-abstract/
│   ├── SKILL.md                          # Cross-agent Skill instructions
│   ├── scripts/
│   │   ├── fetch_elite_fonts.py          # Official STIX Two + IBM Plex Sans OTF downloader
│   │   ├── render_svg_to_pdf.py          # SVG -> exact journal-width vector PDF + 300-DPI PNG
│   │   └── check_readability.py          # IEEE print-scale pt/px & math hygiene auditor
│   ├── templates/
│   │   └── isometric_primitives.py       # 3D IsometricBox, water column, machined cylinders, Leica loupes
│   └── references/
│       └── visual_craft_checklist.md     # Anti-AI craft rules, pt/px math, underwater blueprint
└── examples/
    ├── underwater_auv/
    │   ├── build_underwater_example.py   # Complete 3D underwater AUV example
    │   └── preview.png                   # 300-DPI preview
    └── tabletop_robotics/
        ├── build_tabletop_example.py     # Generic 3D tabletop robotics example
        └── preview.png                   # 300-DPI preview
```

## License

MIT License — see [LICENSE](LICENSE).
