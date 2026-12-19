---
name: scientific-3d-graphical-abstract
description: >-
  Self-contained single-file skill for designing and building publication-grade
  3D isometric scientific graphical abstracts (IEEE, Nature, Science Robotics)
  as programmatic vector SVG compiled to true vector PDF via headless Chrome or
  Edge, using embedded STIX Two Text/Math and IBM Plex Sans fonts. Zero external
  file links required — paste or upload this single Markdown file into any AI
  assistant.
---

# Scientific 3D Graphical Abstract (Single-File Standalone Skill)

Use this self-contained guide to generate publication-ready 3D isometric graphical abstracts as **pure programmatic vector SVG** built in Python, exported to **true vector PDF** at exact journal width via headless Chrome/Edge, and visually checked at 300 DPI.

---

## 1. Layout & Editorial Rules (Follow Strictly)

- **Open 3D Artwork Composition (No Boxy Column Grids):**
  - Anchor the center on **one 3D isometric workspace** (e.g., an optical tabletop, a 3D underwater seabed + translucent water column, or a hardware testbed).
  - Add **1–2 circular optical zoom loupes** above the centerpiece to show key equations or geometric mechanisms up close.
  - Place inputs (robot/vehicle hardware, sensors, neural backbone) on the **left**, a single clean quantitative payoff plot + real hardware/simulation photos on the **right**, and a receding-horizon / closed-loop return arrow along the **bottom**.
- **Zero Secondary Titles & Zero Long Sentences:** Use crisp 1–4 word labels and exact math notation only.
- **Calm Publication Color Discipline (No AI-Style Gradients/Neon):**
  - Pure white `#FFFFFF` outer page margin so the figure blends invisibly onto an IEEE/journal PDF.
  - Near-monochrome structural palette: obsidian ink (`#15181D`), dark graphite (`#323842`), pewter gray (`#6B7482`), fine silver hairlines (`0.6–0.8 px`, `#C5CDD7`), soft diffused `<feGaussianBlur>` shadows (`opacity 0.06–0.11`).
  - **One surgical accent color** (e.g., Oxford Carmine `#9F252B` for constraints/hazards/active actions) plus one quiet slate tone (`#2B4861`) for secondary physics/water cues.
  - **Never** use heavy `1.5 px` pure-black boxes, blunt offset shadow rectangles, or fuzzy radial background glow blobs.
- **Seamless Photos & Renders:**
  - For white-background hardware renders (CAD/arm/vehicle PNGs), set `style="mix-blend-mode: multiply;"` on `<image>` to remove the white rectangle automatically.
  - Frame real experiment/simulation screenshots inside a `3.5 px` white mat border + `0.7 px` silver hairline + soft shadow + translucent small-caps label tag.

---

## 2. Parametric 3D Isometric Geometry in Python

Map normalized 3D coordinates $(u, v, z) \in [0, 1]^3$ to 2D SVG pixels:

```python
def iso_pt(u: float, v: float, z: float = 0.0,
           L=(240.0, 386.0), T=(556.0, 252.0), R=(878.0, 322.0), B=(584.0, 468.0),
           z_scale: float = 115.0) -> tuple[float, float]:
    x = (1 - u) * (1 - v) * L[0] + u * (1 - v) * B[0] + (1 - u) * v * T[0] + u * v * R[0]
    y = (1 - u) * (1 - v) * L[1] + u * (1 - v) * B[1] + (1 - u) * v * T[1] + u * v * R[1] - z * z_scale
    return (x, y)
```

- **Physical 3D Depth Cues:**
  - **Machined 3D cylinders:** 5-stop horizontal metallic `<linearGradient>` (`#222832 -> #596474 -> #7A8697 -> #2F3744 -> #191E26`), brushed top ellipse + inner chamfer ring, and soft elliptical contact ambient occlusion underneath.
  - **Translucent glass exclusion walls / water surfaces:** Vertical `<linearGradient>` (`opacity 0.28 -> 0.05`) + razor-thin white top-edge rim highlight (`stroke="#FFFFFF" stroke-opacity="0.68"`).
  - **Elevated 3D trajectories:** Draw a soft dashed/blurred projection of the same spline on the floor/seabed (`z = 0`) directly underneath the 3D path (`z > 0`) for instant depth perception.
  - **Underwater scenes:** Draw the seabed plinth at `z = 0` with contour isolines, vertical glass front faces up to `z = 0.8`, a translucent water-surface top plane with specular rim, a vertical depth ruler along the front-left corner, and translucent sonar/optical cones from the vehicle down to the seabed.

---

## 3. Publication Fonts & Print-Scale Readability

Download official open-source OTF fonts once into `./fonts/` (Python stdlib `urllib.request`):
- **STIX Two Text** (`Regular`, `Medium`, `SemiBold`, `Bold`, `Italic`, `BoldItalic`) & **STIX Two Math** (`Regular`):
  `https://cdn.jsdelivr.net/gh/stipub/stixfonts@v2.13/fonts/static_otf/`
- **IBM Plex Sans** (`Regular`, `Medium`, `SemiBold`, `Bold`, `Italic`):
  `https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/otf/`

Embed all OTFs inside SVG `<style>` via base64 `@font-face` data URIs, and **always include**:
```css
text, tspan { font-synthesis: none; text-rendering: geometricPrecision; }
```
- Use `'STIX Two Text', 'STIX Two Math', serif` for math (so bold vectors hit real `STIXTwoText-Bold.otf` with zero ugly browser faux-bold).
- Use `'IBM Plex Sans', sans-serif` at weights `500`–`600` for clean technical labels.
- **Never** leave raw `_` or `{}` in SVG math strings — always format subscripts/superscripts with `<tspan dy="...">`.

### Printed Font-Size Floor
For an IEEE two-column `figure*` (`width = 7.16 in = 515.5 pt`):
$$\text{Printed size (pt)} = \text{SVG font-size (px)} \times \frac{W_{\text{in}} \times 72}{W_{\text{viewBox}}}$$
On a `1260 × 588 px` viewBox (`0.409 pt/px`):
- Masthead title: `20–22 px` (`8.2–9.0 pt`)
- Primary math equations: `13.5–16.0 px` (`5.5–6.6 pt`)
- Section/loupe headers & chart labels: `11.0–12.5 px` (`4.5–5.1 pt`)
- Minimum axis ticks / primary `<text>` labels: **`>= 10.5 px`** (`>= 4.3 pt`)

---

## 4. Export Exact-Width Vector PDF + 300-DPI Audit PNG

1. Wrap the SVG in an HTML file with exact print page size (`@page { size: 7.1600in 3.3413in; margin: 0; }`, matching the SVG aspect ratio).
2. Export true vector PDF via headless Chrome or Microsoft Edge:
   ```bash
   chrome --headless=new --disable-gpu --no-pdf-header-footer \
          --print-to-pdf=graphical_abstract.pdf graphical_abstract.html
   ```
3. Rasterize a 300-DPI PNG preview for visual inspection:
   ```bash
   pdftoppm -png -r 300 -singlefile graphical_abstract.pdf graphical_abstract
   ```
   *(If `pdftoppm` is not installed, use Chrome `--headless=new --window-size=1260,588 --force-device-scale-factor=3 --screenshot=graphical_abstract.png graphical_abstract.html`.)*
4. **Visually inspect the 300-DPI PNG** and iterate until there are zero text overlaps, zero clipped loupe chords, zero raw underscores, and every primary label prints at `>= 4.3 pt`.
5. **Upload the `.pdf` (not `.svg`) to Overleaf** and include it with `\includegraphics[width=\textwidth]{graphical_abstract.pdf}`.
