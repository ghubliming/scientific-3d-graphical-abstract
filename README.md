# scientific-3d-graphical-abstract

An agent skill for generating publication-ready 2.5D/3D isometric graphical abstracts (IEEE, *Nature*, *Science Robotics*) as programmatic vector SVG compiled to exact-width PDF. Requires only Python stdlib and headless Chrome/Edge — no Blender, Illustrator, or third-party Python packages.

![Transformer ("Attention Is All You Need") 3D graphical abstract example](examples/transformer_attention/preview.png)

## Scope & Limitations

This is a **publication-style isometric vector-diagram skill**, not a general-purpose 3D mesh or CAD modeler.

| Aspect | Status | Details |
| :--- | :--- | :--- |
| **Visual style & typography** | **Fixed** | Near-monochrome ink + single surgical accent color, embedded **STIX Two Text/Math** + **IBM Plex Sans** (`font-synthesis: none`), print-scale readability floor (`>= 4.3 pt`), fine hairlines, soft diffused shadows, pure `#FFFFFF` outer margins, and exact-width vector PDF output. |
| **2.5D/3D vector primitives** | **Fixed** | Parametric `IsometricBox` planes and plinths, water columns, machined cylinders, translucent glass walls, elevated 3D splines with ground shadows, circular zoom loupes, and white passe-partout photo mats. |
| **Layout, width & domain** | **Flexible** | Not locked to a single left–center–right template. Works at single-column (`3.5 in`), two-column (`7.16 in`), or custom widths, with 0/1/2 zoom loupes, 2-panel comparisons, tabletops, drone corridors, optics benches, underwater columns, or ML/DL manifolds. |
| **Complex 3D meshes** | **Out of scope natively** | Cannot synthesize organic, photorealistic, or finely articulated 3D geometry from scratch (e.g., detailed robot arms or custom ROV hulls). Export a clean white-background PNG from MuJoCo, CAD, or Blender and composite it into the SVG via `mix-blend-mode: multiply` or a white gallery mat. |

## Installation

### Coding Agents (Skill Folder)

Copy `skills/scientific-3d-graphical-abstract/` into your agent's skills directory:

| Agent | Path |
| :--- | :--- |
| **Claude Code** | `.claude/skills/scientific-3d-graphical-abstract/` (or `~/.claude/skills/`) |
| **Antigravity** | `.agents/skills/scientific-3d-graphical-abstract/` |
| **Codex** | `.codex/skills/scientific-3d-graphical-abstract/` |
| **Cursor** | `.cursor/skills/scientific-3d-graphical-abstract/` (or `.agents/skills/`) |

The agent discovers `SKILL.md` automatically along with the bundled helper scripts and primitive templates.

### Web Chat (Single-File Standalone)

For ChatGPT, Claude.ai, or Gemini without installing a skill folder, attach [`standalone/scientific-3d-graphical-abstract.md`](standalone/scientific-3d-graphical-abstract.md) alongside your paper abstract or sketch, then run the generated Python script locally.

## Requirements

- **Python 3.9+** (standard library only — no `pip install`)
- **Google Chrome** or **Microsoft Edge** (headless vector PDF export)
- Optional: **`pdftoppm`** (Poppler / MiKTeX / TeX Live) for 300-DPI PNG previews; falls back to Chromium screenshots if absent

## Usage

The pipeline compiles a Python-generated SVG (with embedded OTF fonts) to an exact journal-width PDF and a 300-DPI PNG for visual inspection:

```bash
# Download STIX Two + IBM Plex Sans OTF fonts once
python skills/scientific-3d-graphical-abstract/scripts/download_fonts.py --out ./fonts

# Compile SVG to exact-width vector PDF (7.16 in = IEEE figure*) + 300-DPI PNG
python skills/scientific-3d-graphical-abstract/scripts/render_svg_to_pdf.py figure.svg --width-in 7.16 --dpi 300

# Check printed font-size floors and math text hygiene
python skills/scientific-3d-graphical-abstract/scripts/check_readability.py figure.svg --width-in 7.16
```

### LaTeX / Overleaf

Include the exported **vector `.pdf`**, not the raw `.svg` (`pdflatex`/Inkscape does not reliably render embedded base64 OTF fonts, `mix-blend-mode: multiply`, or SVG blur filters):

```latex
\begin{figure*}[t]
    \centering
    \includegraphics[width=\textwidth]{graphical_abstract.pdf}
    \caption{Overview of the proposed framework.}
    \label{fig:framework_overview}
\end{figure*}
```

## Examples

Run any reference builder to regenerate its vector PDF and 300-DPI preview:

```bash
python examples/transformer_attention/build_transformer_example.py
python examples/underwater_auv/build_underwater_example.py
python examples/tabletop_robotics/build_tabletop_example.py
```

- **`examples/transformer_attention/`** — Twin 3D isometric Encoder/Decoder stacks (*Attention Is All You Need*), elevated cross-attention bridge, causal mask, positional-encoding spectrum, dual attention loupes, and WMT'14 BLEU card (shown at top).
- **`examples/underwater_auv/`** — 3D seabed and water column, sonar cone, suspended trajectories, dual zoom loupes, and metric plot:

![Underwater AUV graphical abstract example](examples/underwater_auv/preview.png)

- **`examples/tabletop_robotics/`** — Machined isometric tabletop workspace with glass exclusion wall and dual zoom loupes:

![Tabletop robotics graphical abstract example](examples/tabletop_robotics/preview.png)

## Repository Structure

```text
scientific-3d-graphical-abstract/
├── README.md
├── LICENSE
├── standalone/
│   └── scientific-3d-graphical-abstract.md   # Self-contained single-file skill
├── skills/scientific-3d-graphical-abstract/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── download_fonts.py                 # Fetches STIX Two + IBM Plex Sans OTFs
│   │   ├── render_svg_to_pdf.py              # SVG -> exact-width PDF + 300-DPI PNG
│   │   └── check_readability.py              # Print-scale pt/px, loupe-chord & math audit
│   ├── templates/
│   │   └── isometric_primitives.py           # IsometricBox, shaders, loupes, splines
│   └── references/
│       └── visual_craft_checklist.md         # Craft rules, pt/px math, domain notes
└── examples/
    ├── transformer_attention/
    │   ├── build_transformer_example.py
    │   └── preview.png
    ├── underwater_auv/
    │   ├── build_underwater_example.py
    │   └── preview.png
    └── tabletop_robotics/
        ├── build_tabletop_example.py
        └── preview.png
```

## License

MIT — see [LICENSE](LICENSE).
