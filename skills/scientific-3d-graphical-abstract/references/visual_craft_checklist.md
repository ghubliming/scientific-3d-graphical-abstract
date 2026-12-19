# Visual Craft & Domain Adaptation Checklist

Distilled lessons from iterating a publication-grade IEEE graphical abstract from early wireframe drafts to final museum-grade vector artwork.

## 1. Why Programmatic Figures Look "Cheap" vs. "Expensive"

| Avoid ("Cheap / AI Wireframe") | Use Instead ("Nature / Leica / MIT Press") |
| :--- | :--- |
| Heavy uniform `1.2–2.0 px` pure-black `#000` boxes | Fine `0.6–0.8 px` cool-silver hairlines (`#C5CDD7`) + crisp `1.8 px` top accent rule |
| Blunt `4 px` solid gray offset shadow rectangles | Soft diffused multi-layer `<feGaussianBlur>` museum lift shadows (`opacity 0.06–0.11`) |
| Flat 2-color cylinders with cartoon white specular ovals | 5-stop metallic cylindrical gradients + chamfered bevel ring + elliptical contact ambient occlusion |
| Blurry neon/pastel radial background glow blobs | Pure gallery-white `#FFFFFF` edges + subtle faded optical dot-matrix strictly under the centerpiece |
| AI brand palettes (cream/terracotta, teal/emerald, purple/blue) | Calm near-monochrome ink (`#15181D`, `#323842`, `#6B7482`) + 1 surgical accent (e.g., Oxford Carmine `#9F252B` or Deep Abyssal Navy `#1C4366`) |
| Browser faux-bold on math fonts (`STIXTwoMath-Regular`) | Load full `STIX Two Text` static OTF weights (`400–700`, `Italic`) + `STIX Two Math` + `font-synthesis: none` |
| Heavy `700 Bold` sans labels everywhere | Sleek `IBM Plex Sans 500/600` with wide letter-spacing (`0.6–1.0 px`) for uppercase section tags |
| Raw screenshots pasted in hard black frames | White passe-partout mat (`3.5 px`) + hairline silver frame + frosted translucent caption tag |
| Multiple column boxes + long bullet lists + secondary subtitles | Open single-scene 3D isometric centerpiece + 1–2 optical drafting loupes + tight math/tags only |

## 2. Print-Scale Readability Math (IEEE Two-Column `figure*`)

For an IEEE two-column `figure*` (`width = 7.16 in = 515.5 pt`):

$$\text{Printed size (pt)} = \text{SVG font-size (px)} \times \frac{515.5}{W_{\text{viewBox}}}$$

At `W_viewBox = 1260 px` (`0.409 pt/px`):
- Masthead display (`STIX Two Text SemiBold`): `20–22 px` (`8.2–9.0 pt`)
- Hero empirical metric (e.g., `−95%`): `32–36 px` (`13–15 pt`)
- Primary math equations (`STIX Two Text` + `STIX Two Math`): `13.5–16.0 px` (`5.5–6.6 pt`)
- Section / loupe headers (`IBM Plex Sans 600`): `11.0–12.5 px` (`4.5–5.1 pt`)
- Minimum axis ticks / micro-labels: **`>= 10.5 px`** (`>= 4.3 pt`) — never drop to `7–9 px`!

## 3. Adapting This 3D Isometric Pipeline for Underwater / Marine Papers

The exact same parametric isometric engine (`iso_pt(u, v, z)`) adapts directly to underwater robotics, AUV/ROV navigation, acoustic sensing, or subsea manipulation:

- **3D Centerpiece Volume (Water Column + Seabed Plinth):**
  - Draw the **seabed plane** at $z = 0$ with sculpted bathymetric contour lines (subtle smooth cubic Bézier isolines + matte slate-stone elevation shading) and an engraved depth ruler along the front vertical cut edge (`0 m` to `−50 m`).
  - Draw the **water surface** at $z = H$ as a translucent horizontal isometric plane (`opacity 0.14`, thin white specular front rim, subtle sine-wave surface ripple hairlines) and delicate vertical glass corner edges enclosing the 3D water column.
  - Render **subsea obstacles / structures** (pilings, hydrothermal vents, pipes, reef keep-out domes) using the same 5-stop machined cylinders and translucent crimson/amber safety-margin shells.
- **3D Underwater Vehicles & Physics Cues:**
  - Place an AUV/ROV photo or CAD render with `mix-blend-mode: multiply` (or clean transparent PNG) suspended inside the water column, casting a **soft projected shadow directly onto the seabed at $z = 0$** (plus a delicate vertical altitude drop-line showing height $h_t$ above seabed — instant 3D depth perception!).
  - Draw **multibeam sonar / acoustic cones** or **optical camera frustums** as silky translucent gradient wedges from the vehicle nose down to the seabed swath.
  - Draw **ocean current vector fields** as fine pale-slate directional quiver arrows or silky cubic streamlines sweeping gently across the water column.
- **Optical Zoom Loupes (Top):**
  - **Loupe 1 (Perception / Physics Model):** e.g., acoustic/optical fusion, hydrodynamic drag model, or learned flow/policy objective.
  - **Loupe 2 (Control / Safety / Localization):** e.g., CBF/projection safety boundary, current-disturbance rejection, or SLAM factor-graph inset.
- **Right Column:**
  - Top: Single crisp quantitative payoff card (e.g., tracking error / energy / planning latency vs. current speed or visibility).
  - Middle: 1–2 real tank/field/simulator underwater frames in white passe-partout gallery mats.
- **Palette Discipline for Underwater:**
  - Keep **pure gallery white `#FFFFFF`** outside the 3D volume so it melts cleanly onto an IEEE PDF page!
  - Use calm **obsidian ink + cool slate-silver** for the structural drawing, a **whisper-light abyssal slate-blue tint (`#EBF2F7` at `0.15–0.35` opacity)** strictly inside the isometric water volume, and **one surgical accent** (Oxford Carmine `#9F252B` or Signal Ochre `#B86B19`) for hazards/constraints/active control vectors.

## 4. Overleaf Delivery Rule

Always upload the exported **true vector `.pdf`** (`\includegraphics[width=\textwidth]{figure.pdf}`) to Overleaf `Figures/`. Do not rely on `\usepackage{svg}` / Inkscape in Overleaf `pdflatex`, which breaks embedded base64 OTF `@font-face` fonts, `mix-blend-mode: multiply`, and `<feGaussianBlur>` filters.
