# Scientific 3D Graphical Abstract Skill

Build **publication-ready 3D isometric graphical abstracts** (IEEE, *Nature*, *Science Robotics*) using Python + vector SVG + headless Chrome/Edge PDF export — **no Blender, no Adobe Illustrator, no raster AI image artifacts, and no `pip install`**.

---

## How the Skill Trigger Pipeline Works

When you give this skill to an AI assistant, it turns a plain-English description of your paper into an exact-width vector PDF through a repeatable 5-step loop:

```mermaid
flowchart LR
    A["1. Load Skill<br/>(Drop folder OR paste 1 .md file)"] --> B["2. Your Prompt<br/>(Paper abstract + rough layout)"]
    B --> C["3. AI Writes Python 3D SVG<br/>(Isometric math + STIX Two fonts)"]
    C --> D["4. Auto-Compile & Audit<br/>(Chrome Vector PDF + 300-DPI PNG<br/>+ pt/px readability check)"]
    D --> E["5. Visual Polish Loop<br/>(Fix overlaps & upload PDF to Overleaf)"]
```

1. **You load the skill** (either as a single `.md` file or as a drop-in folder).
2. **You describe your paper** (method equations, 3D scene idea, key table/plot metric, and any hardware/experiment PNGs).
3. **The AI triggers the skill** and generates a Python script that builds a pure vector 3D isometric SVG with embedded publication fonts (**STIX Two Text/Math** + **IBM Plex Sans**).
4. **Headless Chrome/Edge exports an exact journal-width vector PDF** (e.g., `7.16 in` for IEEE two-column `figure*`) plus a **300-DPI PNG preview**, and `check_readability.py` verifies every label stays legible in print (`>= 4.3 pt`).
5. **You (or the agent) inspect the PNG**, tweak any crowded label in seconds, and drop the final `.pdf` directly into Overleaf.

---

## What This Skill Locks In vs. What It Is Not

This is a **publication-taste and 2.5D/3D isometric vector-diagram skill** — **not** a general-purpose 3D mesh/CAD modeler (like Blender).

| Dimension | Fixed or Flexible? | What to Expect |
| :--- | :--- | :--- |
| **Visual taste & publication quality** | **Anchored (Locked In)** | Calm near-monochrome ink + one surgical accent color, embedded **STIX Two Text/Math** + **IBM Plex Sans** (`font-synthesis: none`), IEEE print-scale `pt/px` floors (`>= 4.3 pt`), fine hairlines, soft diffused shadows, pure `#FFFFFF` page margins, and exact-width vector PDF export. |
| **2.5D/3D isometric vector style** | **Anchored (Locked In)** | Clean geometric primitives: parametric isometric planes and plinths, water columns, machined cylinders, translucent glass walls, elevated 3D trajectories with ground shadows, circular optical zoom loupes, and white passe-partout photo framing. |
| **Layout, column width & domain** | **Flexible (Not Fixed)** | Does **not** force one fixed left–center–right template. Prompt freely for single-column (`3.5 in`) or two-column (`7.16 in`) widths, 0/1/2 zoom loupes, 2-panel comparisons, tabletops, drone corridors, optics benches, underwater water columns, or ML/DL latent manifolds. |
| **Complex organic / articulated 3D meshes** | **Out of Scope Natively** | Cannot generate photorealistic or finely articulated 3D geometry from scratch (e.g., a detailed multi-DOF robot arm or custom ROV hull). Use the hybrid workflow below instead. |

> **Hybrid Trick for Complex Hardware or Meshes:** Export one clean white-background PNG from **MuJoCo**, **CAD**, or **Blender**, and let this skill composite it seamlessly (`mix-blend-mode: multiply` or white passe-partout gallery mats) inside the 3D isometric vector diagram alongside crisp math, trajectories, zoom loupes, and plots.

---

## Tested Examples (Built & Verified with This Pipeline)

### Example 1 — 3D Underwater AUV Planning (`examples/underwater_auv/`)

**Prompt used to trigger the pipeline:**
> *"Use the `scientific-3d-graphical-abstract` skill to create a 7.16 in IEEE two-column 3D graphical abstract for an underwater AUV trajectory planning paper (`UW-MPC`). Include a 3D seabed + translucent water column with depth scale, subsea obstacles with +gamma keep-out zones, a suspended 3D AUV trajectory casting a seabed shadow, a multibeam sonar cone, two circular zoom loupes (Hydrodynamics & Safety Projection), and a tracking-drift payoff plot."*

**Actual rendered 300-DPI output (`examples/underwater_auv/preview.png`):**

![3D Underwater AUV Graphical Abstract](examples/underwater_auv/preview.png)

**Verified build & print-readability check:**
```text
Built examples/underwater_auv/underwater_example.pdf (609,252 bytes) | Preview: preview.png
Readability audit: PASS (min_primary_pt=4.34 pt)
```

### Example 2 — 3D Tabletop Robotics Workspace (`examples/tabletop_robotics/`)

![3D Tabletop Robotics Graphical Abstract](examples/tabletop_robotics/preview.png)

```text
Built examples/tabletop_robotics/tabletop_example.pdf (138,144 bytes) | Preview: preview.png
Readability audit: PASS (min_primary_pt=4.5 pt)
```

---

## Which Version Should You Use? (Beginner Guide)

This repository includes **two versions** of the exact same workflow so you can pick whichever matches how you use AI:

| Version | File(s) to Grab | Best For | Setup Needed |
| :--- | :--- | :--- | :--- |
| **Method 1: Single `.md` File** | [`standalone/scientific-3d-graphical-abstract.md`](standalone/scientific-3d-graphical-abstract.md) | **AI beginners** using ChatGPT, Claude.ai, Gemini web chat, or emailing one file to a collaborator | **Zero setup** — just upload or paste 1 file |
| **Method 2: Skill Folder** | [`skills/scientific-3d-graphical-abstract/`](skills/scientific-3d-graphical-abstract/) | **Coding agents** (Antigravity, Claude Code, Codex, Cursor) — includes pre-tested Python helper scripts so fonts, 3D shaders, and Chrome export work reliably on the first run | Copy 1 folder into `.agents/skills/` or `.claude/skills/` |

### Requirements on Your Computer (To Run the Generated Python Script)
- **Python 3.9+** (uses standard library only — **no `pip install`**)
- **Google Chrome** or **Microsoft Edge** (used automatically in headless mode to export vector PDF)
- Optional: **`pdftoppm`** (included with MiKTeX / TeX Live / Poppler; falls back to Chrome screenshots automatically if not installed)

---

## Method 1 — Easiest for Beginners (1 Single `.md` File, Any AI Chat)

If you have never used a coding agent before and only use **ChatGPT, Claude.ai, or Gemini in your browser**:

1. Download **one file**: [`standalone/scientific-3d-graphical-abstract.md`](standalone/scientific-3d-graphical-abstract.md).
2. Open a new chat in ChatGPT / Claude / Gemini and **attach that `.md` file** (plus a rough hand sketch or your paper abstract).
3. Paste a prompt like:
   > *"Read the attached `scientific-3d-graphical-abstract.md` skill and write a complete, runnable Python script that generates a 3D graphical abstract for my paper (7.16 in IEEE two-column width). Here is my paper summary and key equations: [paste abstract/notes]."*
4. Save the Python script the AI gives you (e.g., `make_fig1.py`) and run it in your terminal:
   ```bash
   python make_fig1.py
   ```
5. Open the generated `graphical_abstract.png` preview. If any text overlaps or looks off, **upload that PNG back into the chat** and say *"Move label X slightly left and make equation Y larger."*
6. When happy, upload **`graphical_abstract.pdf`** to Overleaf.

---

## Method 2 — Best for Coding Agents (Drop-In Skill Folder)

If you use **Antigravity, Claude Code, Codex, or Cursor**, dropping the skill folder lets the agent automatically download fonts, build the SVG, run headless Chrome, check `pt/px` readability, and inspect its own PNG render in a single loop:

1. Copy the folder `skills/scientific-3d-graphical-abstract/` into your project (or global) skills directory:

   | Tool | Folder Destination |
   | :--- | :--- |
   | **Antigravity** | `.agents/skills/scientific-3d-graphical-abstract/` (or `~/.gemini/config/skills/...`) |
   | **Claude Code** | `.claude/skills/scientific-3d-graphical-abstract/` (or `~/.claude/skills/...`) |
   | **Codex** | `.agents/skills/scientific-3d-graphical-abstract/` (or `~/.codex/skills/...`) |
   | **Cursor** | `.cursor/skills/scientific-3d-graphical-abstract/` (also reads `.agents/skills/`) |

2. Open your project in the agent and type:
   > *"Use the `scientific-3d-graphical-abstract` skill to build a 3D graphical abstract for our paper at 7.16 in IEEE width, run the readability check, inspect the 300-DPI PNG for overlaps, and polish until clean."*

No config files or installers are needed — the agent discovers `SKILL.md` automatically.

---

## Try Running the Examples Yourself

```bash
# Download official STIX Two + IBM Plex Sans fonts (one-time)
python skills/scientific-3d-graphical-abstract/scripts/download_fonts.py --out ./fonts

# Build the 3D Underwater AUV graphical abstract -> vector PDF + 300-DPI PNG
python examples/underwater_auv/build_underwater_example.py

# Build the 3D Tabletop Robotics graphical abstract -> vector PDF + 300-DPI PNG
python examples/tabletop_robotics/build_tabletop_example.py

# Render any custom SVG to exact IEEE width (7.16 in) and audit print readability
python skills/scientific-3d-graphical-abstract/scripts/render_svg_to_pdf.py my_fig.svg --width-in 7.16 --dpi 300
python skills/scientific-3d-graphical-abstract/scripts/check_readability.py my_fig.svg --width-in 7.16
```

### Including in Overleaf / LaTeX

Upload the exported **vector `.pdf`** (not raw `.svg`, because Overleaf `pdflatex` / Inkscape does not reliably render embedded base64 OTF fonts, `mix-blend-mode: multiply`, or SVG blur filters):

```latex
\begin{figure*}[t]
    \centering
    \includegraphics[width=\textwidth]{graphical_abstract.pdf}
    \caption{Overview of the proposed framework.}
    \label{fig:framework_overview}
\end{figure*}
```

---

## Repository Layout

```text
scientific-3d-graphical-abstract/
├── README.md
├── LICENSE
├── standalone/
│   └── scientific-3d-graphical-abstract.md   # Method 1: Self-contained 1-file skill (no links, paste anywhere)
├── skills/scientific-3d-graphical-abstract/  # Method 2: Drop-in folder skill for coding agents
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── download_fonts.py                 # Downloads official STIX Two Text/Math + IBM Plex Sans OTFs
│   │   ├── render_svg_to_pdf.py              # SVG -> exact journal-width vector PDF + 300-DPI PNG
│   │   └── check_readability.py              # IEEE print-scale pt/px & math hygiene checker
│   ├── templates/
│   │   └── isometric_primitives.py           # 3D IsometricBox, water column, machined cylinders, optical loupes
│   └── references/
│       └── visual_craft_checklist.md         # Print-scale rules, anti-AI styling, underwater blueprint
└── examples/
    ├── underwater_auv/
    │   ├── build_underwater_example.py
    │   └── preview.png
    └── tabletop_robotics/
        ├── build_tabletop_example.py
        └── preview.png
```

## License

MIT License — see [LICENSE](LICENSE).
