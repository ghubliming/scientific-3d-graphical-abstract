# Visual Craft, Semantic Color & Layout Checklist (v2)

Distilled design and layout rules for producing cohesive, publication-grade 3D vector graphical abstracts without AI-infographic clutter.

## 1. Surface & Typography Craft ("Cheap Wireframe" vs. "Publication Plate")

| Avoid ("Cheap / AI Wireframe") | Use Instead ("Nature / IEEE / MIT Press") |
| :--- | :--- |
| Heavy uniform `1.2–2.0 px` pure-black `#000` boxes | Fine `0.65–0.75 px` cool-silver hairlines (`#C5CDD7`) + crisp `1.8 px` top accent rule |
| Blunt `4 px` solid gray offset shadow rectangles | Soft diffused multi-layer `<feGaussianBlur>` elevation shadows (`opacity 0.06–0.10`) |
| Flat 2-color cylinders with cartoon white specular ovals | 5-stop metallic cylindrical gradients + chamfered bevel ring + elliptical contact ambient occlusion |
| Blurry neon/pastel radial background glow blobs | Pure gallery-white `#FFFFFF` edges + subtle faded optical dot-matrix strictly under the centerpiece |
| Browser faux-bold on math fonts (`STIXTwoMath-Regular`) | Load full `STIX Two Text` static OTF weights (`400–700`, `Italic`) + `STIX Two Math` + `font-synthesis: none` |
| Heavy `700 Bold` sans labels everywhere | Sleek `IBM Plex Sans 500/600` with wide letter-spacing (`0.6–0.9 px`) for uppercase section tags |
| Raw screenshots pasted in hard black frames | White-mat border (`3.5 px`) + hairline silver frame + frosted translucent caption tag |

## 2. Four Structural Layout Laws (Workflow v2)

### Law 1 — Strict Single-Polarity Accent Color
- **Never overload the accent hue with opposite meanings.** If Oxford Carmine (`#9F252B`) highlights a bottleneck (`Recurrent O(n)`), a blocked causal mask (`−∞`), or an excluded obstacle zone (`+γ`), it must **never** also highlight a winning benchmark bar, a selected trajectory, or an argmax output.
- **Standard semantic assignment:**
  - **Oxford Carmine (`#9F252B`):** Strictly constraints, causal masks, safety boundaries, violations, and degraded baselines.
  - **Obsidian Ink (`#15181D`) + Steel-Slate (`#2B4861`):** Proposed architecture, active mechanisms, selected outputs, and winning benchmark bars.

### Law 2 — Two-Idiom Container Budget (Unify Container Language)
- Mixing rounded cards, sharp-cornered boxes, open left-bar text blocks, and floating circles makes a figure look like stitched-together templates.
- **Limit every figure to at most 2 container idioms:**
  1. **Circular Optical Zoom Loupes (max 1–2):** Use *only* when tethered via a fading optical frustum + dashed target reticle to a specific geometric locus on the 3D centerpiece. Do **not** replace physical zoom loupes with rectangular cards (which collapses the figure back into a boxy 3-column dashboard), and do **not** use untethered circles as generic equation boxes.
  2. **Unified Hairline Editorial Plates:** Give every non-loupe side panel/table the **exact same visual grammar** — `rx="2.0"`, `stroke="#C5CDD7" stroke-width="0.75"`, `1.8 px` top rule, subtle diffused lift shadow, and **`14–18 px` internal padding**.

### Law 3 — Circle-Chord Geometry & Arrow-Halo Clearance
- Inside a circular loupe of inner radius $R$, the horizontal chord width at vertical offset $\Delta y$ shrinks to $2\sqrt{R^2 - \Delta y^2}$.
  - Place loupe titles at $|\Delta y| \le 0.58 R$ so every text corner maintains **`>= 10–12 px` radial clearance** from the inner bezel (`check_readability.py` v2 audits this automatically).
- **Never let an arrow slice behind naked letters:** Either increase inter-slab spacing so labels sit completely clear of connectors, or place a tight white backing pill (`rx="2" fill="#FFFFFF" fill-opacity="0.94"`) behind the label.

### Law 4 — Cognitive Spatial Grouping (Stop Diagonal Ping-Pong)
- Keep input/mechanism panels (e.g., Positional Encoding, sensor encoders) physically adjacent to the exact 3D layer they feed.
- Group theoretical complexity and empirical benchmark tables together into a single cohesive **Payoff / Evaluation** zone (usually on the right) instead of splitting Table 1 top-left and Table 2 bottom-right.

## 3. Print-Scale Readability Math (IEEE Two-Column `figure*`)

For an IEEE two-column `figure*` (`width = 7.16 in = 515.5 pt`):

$$\text{Printed size (pt)} = \text{SVG font-size (px)} \times \frac{515.5}{W_{\text{viewBox}}}$$

At `W_viewBox = 1260 px` (`0.409 pt/px`):
- Masthead display (`STIX Two Text SemiBold`): `20–22 px` (`8.2–9.0 pt`)
- Hero empirical metric (e.g., `−95%`, `28.4`): `28–34 px` (`11.5–14 pt`)
- Primary math equations (`STIX Two Text` + `STIX Two Math`): `13.5–16.0 px` (`5.5–6.6 pt`)
- Section / loupe headers (`IBM Plex Sans 600`): `11.0–12.5 px` (`4.5–5.1 pt`)
- Minimum axis ticks / primary `<text>` labels: **`>= 10.5 px`** (`>= 4.3 pt`).

## 4. Adapting to Diverse Domains

- **Deep Learning / Sequence Models:** Sculpted twin or multi-stage 3D isometric tensor slabs (`iso_slab_pts`) with projected attention/feature heatmaps on top faces, elevated 3D cross-layer bridges, and tethered zoom loupes for inner operator equations.
- **Underwater / Marine Robotics:** Seabed plinth at $z = 0$ with bathymetric contours + engraved depth ruler, translucent 3D water column up to $z = H$, suspended vehicle trajectory casting a seabed shadow + vertical altitude drop-line, and translucent sonar swaths.
- **Tabletop / Mobile Robotics:** Machined optical-breadboard plinth with edge ruler ticks, 5-stop metallic cylindrical obstacles, frosted glass safety barriers, and elevated receding-horizon splines.

## 5. Overleaf Delivery Rule

Always upload the exported **true vector `.pdf`** (`\includegraphics[width=\textwidth]{figure.pdf}`) to Overleaf `Figures/`. Do not rely on `\usepackage{svg}` / Inkscape in Overleaf `pdflatex`.
