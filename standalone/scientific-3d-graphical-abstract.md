---
name: scientific-3d-graphical-abstract
description: >-
  Self-contained single-file skill (v2) for designing and building publication-grade
  3D isometric scientific graphical abstracts (IEEE, Nature, Science Robotics)
  as programmatic vector SVG compiled to true vector PDF via headless Chrome or
  Edge, using embedded STIX Two Text/Math and IBM Plex Sans fonts. Zero external
  file links required — paste or upload this single Markdown file into any AI
  assistant.
---

# Scientific 3D Graphical Abstract (Single-File Standalone Skill v2)

Use this self-contained guide to generate publication-ready 3D isometric graphical abstracts as **pure programmatic vector SVG** built in Python, exported to **true vector PDF** at exact journal width via headless Chrome/Edge, and visually checked at 300 DPI.

---

## 1. Four Non-Negotiable Layout & Color Laws (v2)

1. **Open 3D Centerpiece + Two-Idiom Container Budget (No Stitched Box Styles):**
   - Anchor the center on **one sculpted 3D isometric scene** (e.g., optical tabletop, 3D underwater water column, or twin 3D neural stacks).
   - Never mix 3–4 container shapes (rounded cards + sharp boxes + open left-bar blocks + circles). Limit every figure to **at most 2 container idioms**:
     - **Circular Optical Zoom Loupes (max 1–2):** Use *only* when tethered via a fading optical cone + dashed target reticle to a specific locus on the 3D scene. Do not replace physical zoom loupes with rectangular cards (which turns the artwork into a generic 3-column dashboard).
     - **Unified Hairline Editorial Plates:** Give all non-loupe side panels/tables the exact same grammar — `rx="2.0"`, `0.75 px` silver border (`#C5CDD7`), `1.8 px` top rule, soft diffused `<feGaussianBlur>` lift shadow, and **`14–18 px` inner padding**.
2. **Strict Single-Polarity Accent Color:**
   - Never assign the surgical accent (Oxford Carmine `#9F252B`) to conflicting meanings (e.g., both "slow bottleneck/blocked mask" AND "winning benchmark/selected output").
   - Reserve **Oxford Carmine (`#9F252B`)** *exclusively* for constraints, causal masks, safety exclusions, and degraded baselines.
   - Encode the proposed method's hero paths, active outputs, and winning benchmark bars in **Obsidian Ink (`#15181D`)** + **Steel-Slate (`#2B4861`)**.
3. **Cognitive Spatial Grouping (No Diagonal Ping-Pong):**
   - Place input/mechanism panels physically adjacent to the exact 3D layer they feed or explain.
   - Group theoretical complexity and empirical benchmark tables together into one cohesive **Payoff** zone rather than scattering Table 1 top-left and Table 2 bottom-right.
   - Use 1–4 word tags and crisp math only — **zero secondary subtitles and zero long prose sentences**.
4. **Circle-Chord & Arrow-Halo Clearance:**
   - Inside a circular loupe of inner radius $R$, chord width at vertical offset $\Delta y$ shrinks to $2\sqrt{R^2 - \Delta y^2}$. Keep loupe titles within $|\Delta y| \le 0.58 R$ so every text corner stays **`>= 10–12 px`** inside the inner bezel.
   - Never let an arrow slice through naked letters — leave generous inter-layer air and place a white halo backing pill (`rx="2" fill="#FFFFFF" fill-opacity="0.94"`) behind any label near a connector.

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
  - **Elevated 3D trajectories & 3D tensor slabs:** Draw soft ground shadows underneath elevated splines/slabs; project 2D matrices (e.g., attention heatmaps) onto isometric diamond slab tops.
  - **Seamless photos:** Use `style="mix-blend-mode: multiply;"` on white-background hardware PNGs, and frame real screenshots in `3.5 px` white mats. Keep pure `#FFFFFF` outer page margins.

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
- Use `'STIX Two Text', 'STIX Two Math', serif` for math (bold vectors hit genuine `STIXTwoText-Bold.otf`).
- Use `'IBM Plex Sans', sans-serif` at weights `500`–`600` for technical labels.
- Format all subscripts/superscripts with `<tspan dy="...">` (zero literal `_` or `{}`).

### Printed Font-Size Floor (IEEE `figure*` = `7.16 in` = `515.5 pt`)
$$\text{Printed size (pt)} = \text{SVG font-size (px)} \times \frac{W_{\text{in}} \times 72}{W_{\text{viewBox}}}$$
On a `1260 × 588 px` viewBox (`0.409 pt/px`):
- Masthead title: `20–22 px` (`8.2–9.0 pt`)
- Primary math equations: `13.5–16.0 px` (`5.5–6.6 pt`)
- Section/loupe headers & chart labels: `11.0–12.5 px` (`4.5–5.1 pt`)
- Minimum axis ticks / primary `<text>` labels: **`>= 10.5 px`** (`>= 4.3 pt`)

---

## 4. Export Exact-Width Vector PDF + 300-DPI Audit PNG

1. Wrap the SVG in an HTML file with `@page { size: 7.1600in 3.3413in; margin: 0; }` matching the SVG aspect ratio.
2. Export true vector PDF via headless Chrome or Microsoft Edge:
   ```bash
   chrome --headless=new --disable-gpu --no-pdf-header-footer \
          --print-to-pdf=graphical_abstract.pdf graphical_abstract.html
   ```
3. Rasterize a 300-DPI PNG preview (`pdftoppm -png -r 300 -singlefile graphical_abstract.pdf graphical_abstract` or Chrome `--screenshot`), inspect every corner for overlaps, rim crowding, container consistency, and single-polarity color coding, then upload **`graphical_abstract.pdf`** to Overleaf.
