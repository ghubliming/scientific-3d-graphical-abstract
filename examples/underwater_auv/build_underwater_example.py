"""Public Reference Example: 3D Underwater AUV Graphical Abstract (IEEE figure* width).

Demonstrates the full `scientific-3d-graphical-abstract` skill pipeline:
  - Parametric 3D isometric water column + seabed bathymetric plinth + depth ruler
  - Machined subsea obstacles + frosted Oxford-Carmine safety exclusion barriers (+gamma)
  - Suspended 3D AUV trajectory with seabed shadow projection, altitude drop-line, and sonar swath
  - Two precision brushed-metal optical zoom loupes
  - Embedded STIX Two Text/Math + IBM Plex Sans typography (`font-synthesis: none`)
  - Exact 7.16 in IEEE two-column vector PDF + 300-DPI PNG preview

Run from anywhere:
    python examples/underwater_auv/build_underwater_example.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
SKILL_ROOT = REPO_ROOT / "skills" / "scientific-3d-graphical-abstract"

sys.path.insert(0, str(SKILL_ROOT / "scripts"))
sys.path.insert(0, str(SKILL_ROOT / "templates"))

from check_readability import audit_svg
from download_fonts import fetch_fonts
from isometric_primitives import (
    F_MATH,
    F_SANS,
    F_SERIF,
    IsometricBox,
    PALETTE_UNDERWATER as PAL,
    build_font_css,
    core_defs_svg,
    draw_machined_cylinder,
    draw_precision_loupe,
    draw_water_column_box,
    smooth_path,
)
from render_svg_to_pdf import render_svg

FONT_DIR = REPO_ROOT / "fonts"
W_PX, H_PX = 1260.0, 588.0


def build_svg(font_css: str) -> str:
    parts: list[str] = []
    add = parts.append

    C_INK = PAL["ink"]
    C_BODY = PAL["body"]
    C_MUTED = PAL["muted"]
    C_SOFT = PAL["soft"]
    C_SLATE = PAL["slate"]
    C_ACC = PAL["accent"]
    C_RULE = PAL["rule"]
    C_RULE_L = PAL["rule_light"]

    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {W_PX:.0f} {H_PX:.0f}" width="{W_PX:.0f}" height="{H_PX:.0f}">'
    )
    add(f"<style>{font_css}</style>")
    add(f"""<defs>
{core_defs_svg(accent=C_ACC, slate=C_SLATE)}
  <linearGradient id="wafer-outer" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#3F576E"/><stop offset="100%" stop-color="#192836"/>
  </linearGradient>
  <linearGradient id="wafer-mid" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#7089A0"/><stop offset="100%" stop-color="#435A6E"/>
  </linearGradient>
  <linearGradient id="wafer-core" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#225175"/><stop offset="100%" stop-color="#122B40"/>
  </linearGradient>
  <linearGradient id="cone-l1" x1="0%" y1="50%" x2="100%" y2="50%">
    <stop offset="0%" stop-color="{C_SLATE}" stop-opacity="0.09"/><stop offset="100%" stop-color="{C_SLATE}" stop-opacity="0.01"/>
  </linearGradient>
  <linearGradient id="cone-l2" x1="50%" y1="100%" x2="50%" y2="0%">
    <stop offset="0%" stop-color="{C_SLATE}" stop-opacity="0.10"/><stop offset="100%" stop-color="{C_SLATE}" stop-opacity="0.01"/>
  </linearGradient>
  <pattern id="micro-dots" width="18" height="18" patternUnits="userSpaceOnUse">
    <circle cx="9" cy="9" r="0.65" fill="#B2C0CE" fill-opacity="0.38"/>
  </pattern>
  <mask id="fade-dots">
    <radialGradient id="dot-mask-g" cx="50%" cy="54%" r="44%">
      <stop offset="0%" stop-color="#FFFFFF"/><stop offset="70%" stop-color="#FFFFFF" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#000000"/>
    </radialGradient>
    <rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="url(#dot-mask-g)"/>
  </mask>
  <clipPath id="clip-l1"><circle cx="480" cy="126" r="109.0"/></clipPath>
  <clipPath id="clip-l2"><circle cx="754" cy="130" r="115.0"/></clipPath>
</defs>""")

    # Pure gallery-white canvas + faded central dot field
    add(f'<rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="#FFFFFF"/>')
    add(f'<rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="url(#micro-dots)" mask="url(#fade-dots)"/>')

    # Silky background current streamlines
    for idx, dy in enumerate(range(-25, 115, 34)):
        y0 = 186 + dy
        add(
            f'<path d="M 168,{y0 + 30} C 360,{y0 - 20} 590,{y0 + 30} 870,{y0 - 20} '
            f'S 1130,{y0 + 14} 1244,{y0 - 6}" fill="none" stroke="#C4D3E0" '
            f'stroke-width="0.65" stroke-opacity="{0.44 if idx % 2 == 0 else 0.24}" '
            f'stroke-dasharray="{"5 5" if idx % 2 else "none"}"/>'
        )

    # ==========================================================================
    # MASTHEAD (Single line, STIX Two Text SemiBold + Italic)
    # ==========================================================================
    add(f'<rect x="26" y="14" width="2.8" height="22" fill="{C_INK}"/>')
    add(f'<rect x="30.8" y="14" width="1.2" height="22" fill="{C_SLATE}"/>')
    add(f'<text x="41" y="32" font-family="{F_SERIF}" font-size="22.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">UW-MPC</text>')
    add(f'<text x="142" y="31" font-family="{F_SERIF}" font-size="12.2" font-style="italic" fill="{C_MUTED}">3D Underwater Planning under Currents</text>')

    # ==========================================================================
    # CENTERPIECE: 3D ISOMETRIC UNDERWATER VOLUME (SEABED + WATER COLUMN)
    # ==========================================================================
    box = IsometricBox(L=(236, 404), T=(554, 272), R=(880, 340), B=(584, 482), z_scale=108.0)
    draw_water_column_box(add, box, z_surface=0.76)

    # Engraved depth scale labels along front-left vertical cut edge
    p_top = box.pt(0, 0, 0.76)
    p_bot = box.pt(0, 0, 0.0)
    add(f'<text x="{p_top[0] - 8:.1f}" y="{p_top[1] + 4:.1f}" font-family="{F_SANS}" font-size="10.8" font-weight="500" fill="{C_SLATE}" text-anchor="end">0 m</text>')
    add(f'<text x="{p_bot[0] - 8:.1f}" y="{p_bot[1] + 4:.1f}" font-family="{F_SANS}" font-size="10.8" font-weight="500" fill="{C_MUTED}" text-anchor="end">−40 m</text>')

    # Subtle bathymetric contour isolines on seabed
    for rad_u, rad_v in [(0.18, 0.16), (0.30, 0.26)]:
        pts_c = [box.pt(0.28 + rad_u * math.cos(a), 0.64 + rad_v * math.sin(a), 0.0) for a in [i * math.pi / 12 for i in range(25)]]
        add(f'<path d="{smooth_path(pts_c)}" fill="none" stroke="#ACA495" stroke-width="0.6" stroke-dasharray="3 2" stroke-opacity="0.7"/>')

    # Goal beacon plane near back-top
    g1, g2 = box.pt(0.08, 0.88, 0.45), box.pt(0.92, 0.88, 0.45)
    add(f'<line x1="{g1[0]:.1f}" y1="{g1[1]:.1f}" x2="{g2[0]:.1f}" y2="{g2[1]:.1f}" stroke="{C_INK}" stroke-width="1.6" stroke-dasharray="6 3" stroke-opacity="0.72"/>')
    add(f'<text x="{g1[0] + 14:.1f}" y="{g1[1] - 6:.1f}" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="1.0" fill="{C_INK}" transform="rotate(12 {g1[0]+14:.1f} {g1[1]-6:.1f})">TARGET DEPTH</text>')

    # Translucent Oxford-Carmine subsea exclusion barrier (right halfspace reef/tether zone)
    h1, h2 = box.pt(0.66, 0.94, 0.0), box.pt(0.84, 0.06, 0.0)
    h1t, h2t = box.pt(0.66, 0.94, 0.56), box.pt(0.84, 0.06, 0.56)
    c_tr, c_br = box.pt(0.97, 0.94, 0.0), box.pt(0.97, 0.06, 0.0)
    add(f'<polygon points="{h1[0]:.1f},{h1[1]:.1f} {c_tr[0]:.1f},{c_tr[1]:.1f} {c_br[0]:.1f},{c_br[1]:.1f} {h2[0]:.1f},{h2[1]:.1f}" fill="url(#accent-hatch)"/>')
    add(f'<polygon points="{h1[0]:.1f},{h1[1]:.1f} {h2[0]:.1f},{h2[1]:.1f} {h2t[0]:.1f},{h2t[1]:.1f} {h1t[0]:.1f},{h1t[1]:.1f}" fill="url(#glass-accent)" stroke="{C_ACC}" stroke-width="0.9" stroke-opacity="0.82"/>')
    add(f'<line x1="{h1t[0]:.1f}" y1="{h1t[1]+0.8:.1f}" x2="{h2t[0]:.1f}" y2="{h2t[1]+0.8:.1f}" stroke="#FFFFFF" stroke-width="0.8" stroke-opacity="0.65"/>')

    # Keep-out cylinder halo around subsea riser
    kp = box.pt(0.34, 0.54, 0.0)
    add(f'<ellipse cx="{kp[0]:.1f}" cy="{kp[1]:.1f}" rx="50" ry="22.5" fill="{C_ACC}" fill-opacity="0.04" stroke="{C_ACC}" stroke-width="1.05" stroke-dasharray="4.5 3"/>')
    add(f'<ellipse cx="{kp[0]:.1f}" cy="{kp[1]:.1f}" rx="34" ry="15.5" fill="url(#accent-hatch)" stroke="{C_ACC}" stroke-width="0.85"/>')

    # Subsea machined riser / piling obstacles on seabed
    for u, v, h in [(0.34, 0.54, 38.0), (0.62, 0.48, 30.0), (0.50, 0.76, 32.0)]:
        px, py = box.pt(u, v, 0.0)
        draw_machined_cylinder(add, px, py, rx=10.0, ry=4.8, h=h)

    # Ocean current drift quiver arrows inside mid-water (z=0.35)
    for u_c, v_c in [(0.16, 0.54), (0.24, 0.74), (0.74, 0.62), (0.76, 0.30)]:
        p0 = box.pt(u_c, v_c, 0.35)
        p1 = (p0[0] + 24.0, p0[1] - 4.0)
        add(f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{C_SLATE}" stroke-width="1.0" stroke-opacity="0.48" marker-end="url(#arr-slate)"/>')

    # 3D Suspended Trajectories (Raw drifted vs Projected vs Selected z*) + Seabed Shadow!
    raw_uvz = [(0.44, 0.12, 0.42), (0.56, 0.26, 0.40), (0.68, 0.42, 0.38), (0.76, 0.60, 0.40), (0.74, 0.78, 0.44)]
    prj_uvz = [(0.44, 0.12, 0.42), (0.50, 0.28, 0.44), (0.52, 0.46, 0.46), (0.48, 0.64, 0.47), (0.42, 0.82, 0.46)]
    sel_uvz = [(0.44, 0.12, 0.42), (0.44, 0.25, 0.44), (0.42, 0.40, 0.47), (0.38, 0.56, 0.48), (0.34, 0.72, 0.47), (0.30, 0.88, 0.45)]

    raw_3d = [box.pt(*p) for p in raw_uvz]
    prj_3d = [box.pt(*p) for p in prj_uvz]
    sel_3d = [box.pt(*p) for p in sel_uvz]
    sel_sh = [box.pt(u, v, 0.0) for u, v, _ in sel_uvz]

    # Projected shadow directly on seabed (instant 3D height cue!)
    add(f'<path d="{smooth_path(sel_sh)}" fill="none" stroke="#101824" stroke-width="2.4" stroke-opacity="0.16" stroke-dasharray="4 3"/>')
    # Raw current-drifted violating path
    add(f'<path d="{smooth_path(raw_3d)}" fill="none" stroke="{C_ACC}" stroke-width="1.8" stroke-dasharray="5.5 3" stroke-opacity="0.88"/>')
    # Projected safe curve + pull arrows
    add(f'<path d="{smooth_path(prj_3d)}" fill="none" stroke="{C_SLATE}" stroke-width="2.0" stroke-linecap="round"/>')
    for (x1, y1), (x2, y2) in [(raw_3d[2], prj_3d[2]), (raw_3d[3], prj_3d[3])]:
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        add(f'<line x1="{x1 + dx/d*5:.1f}" y1="{y1 + dy/d*5:.1f}" x2="{x2 - dx/d*6:.1f}" y2="{y2 - dy/d*6:.1f}" stroke="{C_SLATE}" stroke-width="1.65" marker-end="url(#arr-slate)"/>')

    # Multibeam sonar swath cone + vertical altitude drop-line from AUV at sel_3d[0] -> seabed!
    auv_x, auv_y = sel_3d[0]
    auv_sh = sel_sh[0]
    sw1, sw2 = box.pt(0.32, 0.24, 0.0), box.pt(0.56, 0.16, 0.0)
    add(f'<polygon points="{auv_x:.1f},{auv_y:.1f} {sw1[0]:.1f},{sw1[1]:.1f} {sw2[0]:.1f},{sw2[1]:.1f}" fill="url(#sonar-cone)"/>')
    add(f'<line x1="{auv_x:.1f}" y1="{auv_y:.1f}" x2="{auv_sh[0]:.1f}" y2="{auv_sh[1]:.1f}" stroke="{C_SLATE}" stroke-width="0.95" stroke-dasharray="3 2"/>')
    add(f'<circle cx="{auv_sh[0]:.1f}" cy="{auv_sh[1]:.1f}" r="3.2" fill="{C_SLATE}" fill-opacity="0.45"/>')

    # Selected 3D plan z* + active first thrust vector u_{0|t}
    add(f'<path d="{smooth_path(sel_3d[1:])}" fill="none" stroke="{C_INK}" stroke-width="2.9" stroke-linecap="round"/>')
    for x, y in sel_3d[2:]:
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.3" fill="#FFFFFF" stroke="{C_INK}" stroke-width="1.5"/>')
    add(f'<line x1="{sel_3d[0][0]:.1f}" y1="{sel_3d[0][1]:.1f}" x2="{sel_3d[1][0]:.1f}" y2="{sel_3d[1][1]+1:.1f}" stroke="{C_SLATE}" stroke-width="4.0" stroke-linecap="round" marker-end="url(#arr-slate)"/>')

    # Sleek vector AUV silhouette suspended in water column at sel_3d[0]
    add(f'<ellipse cx="{auv_x:.1f}" cy="{auv_y:.1f}" rx="17" ry="6.2" transform="rotate(-16 {auv_x:.1f} {auv_y:.1f})" fill="url(#metal-cyl)" stroke="{C_INK}" stroke-width="0.8"/>')
    add(f'<circle cx="{auv_x + 11:.1f}" cy="{auv_y - 3:.1f}" r="2.6" fill="{C_SLATE}" stroke="#FFFFFF" stroke-width="0.6"/>')

    # Clean unobstructed labels on 3D scene
    add(f'<text x="{auv_x - 28:.1f}" y="{auv_y + 18:.1f}" font-family="{F_MATH}" font-size="15.0" font-weight="700" fill="{C_INK}">x<tspan dy="2.5" font-size="10.0" font-style="italic">t</tspan></text>')
    add(f'<text x="{auv_sh[0] + 8:.1f}" y="{(auv_y + auv_sh[1])/2 + 4:.1f}" font-family="{F_MATH}" font-size="13.0" font-style="italic" fill="{C_SLATE}">h<tspan dy="2" font-size="8.8">t</tspan></text>')
    add(f'<rect x="{sel_3d[4][0]-36:.1f}" y="{sel_3d[4][1]-12:.1f}" width="30" height="20" rx="2" fill="#FFFFFF" stroke="#BFC8D4" stroke-width="0.65"/>')
    add(f'<text x="{sel_3d[4][0]-21:.1f}" y="{sel_3d[4][1]+3:.1f}" font-family="{F_MATH}" font-size="15.0" font-weight="700" fill="{C_INK}" text-anchor="middle">z<tspan dy="-3.5" font-size="9.5">⋆</tspan></text>')
    ex_p = box.pt(0.84, 0.28, 0.0)
    add(f'<rect x="{ex_p[0]-42:.1f}" y="{ex_p[1]-11:.1f}" width="84" height="20" rx="2" fill="#FFFFFF" fill-opacity="0.94" stroke="{C_ACC}" stroke-width="0.6"/>')
    add(f'<text x="{ex_p[0]:.1f}" y="{ex_p[1]+3:.1f}" font-family="{F_SANS}" font-size="11.0" font-weight="600" fill="{C_ACC}" text-anchor="middle">+γ keep-out</text>')

    ret_x, ret_y = raw_3d[3][0] - 8, raw_3d[3][1] + 2
    add(f'<circle cx="{ret_x:.1f}" cy="{ret_y:.1f}" r="14.5" fill="none" stroke="{C_SLATE}" stroke-width="1.05" stroke-dasharray="3.5 2.5"/>')

    # ==========================================================================
    # LEFT SPINE: VECTOR AUV DIAGRAM + SENSING CONTEXT + NEURAL WAFER STACK
    # ==========================================================================
    # Clean orthographic AUV schematic card
    add('<rect x="26" y="64" width="168" height="128" rx="2.5" fill="#101826" fill-opacity="0.06" filter="url(#lift-sm)"/>')
    add('<rect x="26" y="61" width="168" height="128" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<text x="36" y="80" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">AUV SENSING</text>')
    # Detailed vector torpedo AUV profile
    add('<polygon points="48,118 62,108 62,134 48,124" fill="#3B4D5E" stroke="#141A21" stroke-width="0.7"/>')
    add('<rect x="62" y="109" width="84" height="24" rx="12" fill="url(#metal-cyl)" stroke="#141A21" stroke-width="0.8"/>')
    add('<path d="M 142,110 A 11,11 0 0,1 142,132 Z" fill="#8BAEC7" fill-opacity="0.75" stroke="#141A21" stroke-width="0.65"/>')
    add('<polygon points="148,121 182,102 182,140" fill="url(#sonar-cone)"/>')
    add('<polygon points="96,133 84,158 118,158" fill="url(#sonar-cone)"/>')
    add(f'<text x="110" y="176" font-family="{F_SANS}" font-size="10.8" font-weight="500" fill="{C_SLATE}" text-anchor="middle">DVL · IMU · Multibeam</text>')

    # State & Context annotation
    add(f'<line x1="36" y1="208" x2="36" y2="260" stroke="{C_INK}" stroke-width="1.6"/>')
    add(
        f'<text x="45" y="228" font-family="{F_MATH}" font-size="15.0" fill="{C_INK}">'
        f'<tspan font-weight="700">x</tspan><tspan dy="2.5" font-size="9.8" font-style="italic">t</tspan>'
        f'<tspan dy="-2.5">=[</tspan><tspan font-weight="700">p</tspan><tspan dy="2.5" font-size="9.5" font-style="italic">t</tspan>'
        f'<tspan dy="-2.5">,</tspan><tspan font-weight="700">ν</tspan><tspan dy="2.5" font-size="9.5" font-style="italic">t</tspan>'
        f'<tspan dy="-2.5">,</tspan><tspan font-weight="700">η</tspan><tspan dy="2.5" font-size="9.5" font-style="italic">t</tspan>'
        f'<tspan dy="-2.5">]</tspan><tspan dy="-4.5" font-size="9.0">⊤</tspan></text>'
    )
    add(f'<text x="45" y="253" font-family="{F_SANS}" font-size="11.6" font-weight="500" fill="{C_SLATE}">Current est. <tspan font-family="{F_MATH}" font-weight="700" font-size="14.2" fill="{C_INK}">ŵ</tspan><tspan dy="2" font-size="9.2" font-style="italic" fill="{C_INK}">t</tspan></text>')

    # Sculpted 5-wafer neural planner stack
    wafers = [
        (220, 74, 13, 64, "wafer-outer"),
        (239, 84, 12, 44, "wafer-mid"),
        (258, 92, 12, 28, "wafer-core"),
        (277, 84, 12, 44, "wafer-mid"),
        (296, 74, 13, 64, "wafer-outer"),
    ]
    for wx, wy, ww, wh, wgrad in wafers:
        add(f'<polygon points="{wx+ww},{wy-5} {wx+ww+3},{wy-3.5} {wx+ww+3},{wy+wh-3.5} {wx+ww},{wy+wh-5}" fill="#171E28" fill-opacity="0.6"/>')
        add(f'<polygon points="{wx},{wy} {wx+ww},{wy-5} {wx+ww},{wy+wh-5} {wx},{wy+wh}" fill="url(#{wgrad})" stroke="#1E2530" stroke-width="0.6"/>')
    add(f'<text x="260" y="158" font-family="{F_SANS}" font-size="12.2" font-weight="600" fill="{C_INK}" text-anchor="middle">Flow Policy</text>')
    add(f'<text x="260" y="175" font-family="{F_SANS}" font-size="11.0" font-weight="500" fill="{C_SLATE}" text-anchor="middle">B=4 · H=10 · 3D</text>')
    add(f'<path d="M 308,132 C 346,196 364,290 426,386" fill="none" stroke="{C_SLATE}" stroke-width="1.25" stroke-dasharray="5 3" marker-end="url(#arr-slate)"/>')

    # ==========================================================================
    # TWO PRECISION-BEZEL OPTICAL ZOOM LOUPES
    # ==========================================================================
    add('<polygon points="310,96 404,44 404,208 310,116" fill="url(#cone-l1)"/>')
    add(f'<polygon points="{ret_x-13:.1f},{ret_y-4:.1f} 660,200 848,198 {ret_x+13:.1f},{ret_y-4:.1f}" fill="url(#cone-l2)"/>')

    # Loupe 1: Hydrodynamics & Flow Model
    draw_precision_loupe(add, 480.0, 126.0, 114.0, C_SLATE)
    add('<g clip-path="url(#clip-l1)">')
    add(f'<text x="480" y="56" font-family="{F_SANS}" font-size="10.8" font-weight="600" letter-spacing="0.8" fill="{C_INK}" text-anchor="middle">HYDRODYNAMICS</text>')
    add(f'<line x1="418" y1="63" x2="542" y2="63" stroke="{C_RULE}" stroke-width="0.6"/>')
    add(
        f'<text x="480" y="88" font-family="{F_MATH}" font-size="14.2" fill="{C_INK}" text-anchor="middle">'
        f'<tspan font-weight="700">M</tspan><tspan font-weight="700">ν̇</tspan>+<tspan font-weight="700">C</tspan>'
        f'<tspan font-weight="700">ν</tspan>+<tspan font-weight="700">D</tspan><tspan font-weight="700">ν</tspan>+'
        f'<tspan font-weight="700">g</tspan>=<tspan font-weight="700">τ</tspan>+<tspan font-weight="700" fill="{C_SLATE}">w</tspan>'
        f'<tspan dy="2.5" font-size="9.2" font-style="italic" fill="{C_SLATE}">t</tspan></text>'
    )
    add(f'<line x1="390" y1="112" x2="570" y2="112" stroke="{C_RULE_L}" stroke-width="0.65"/>')
    add(f'<text x="480" y="136" font-family="{F_SANS}" font-size="11.0" font-weight="600" fill="{C_SLATE}" text-anchor="middle">Current-Compensated Flow</text>')
    add(
        f'<text x="480" y="164" font-family="{F_MATH}" font-size="14.2" fill="{C_INK}" text-anchor="middle">'
        f'ℒ=𝔼‖<tspan font-weight="700">v</tspan><tspan dy="2.5" font-size="9.2">θ</tspan>'
        f'<tspan dy="-2.5">(z,τ,</tspan><tspan font-weight="700" fill="{C_SLATE}">ŵ</tspan>'
        f'<tspan dy="2.5" font-size="9.2" font-style="italic" fill="{C_SLATE}">t</tspan>'
        f'<tspan dy="-2.5">)−</tspan><tspan font-weight="700">d</tspan>‖'
        f'<tspan dy="-4.2" font-size="8.8">2</tspan><tspan dy="6.8" dx="-5.2" font-size="8.8">2</tspan></text>'
    )
    add('</g>')

    # Loupe 2: Safety Projection Π
    draw_precision_loupe(add, 754.0, 130.0, 120.0, C_INK)
    add('<g clip-path="url(#clip-l2)">')
    add(f'<polygon points="804,76 878,76 878,166 818,166" fill="url(#accent-hatch)"/>')
    add(f'<line x1="804" y1="76" x2="818" y2="166" stroke="{C_ACC}" stroke-width="1.25"/>')
    add(f'<line x1="794" y1="76" x2="808" y2="166" stroke="{C_ACC}" stroke-width="0.95" stroke-dasharray="4 2.5"/>')
    add(f'<text x="754" y="58" font-family="{F_SANS}" font-size="10.8" font-weight="600" letter-spacing="0.7" fill="{C_INK}" text-anchor="middle">PROJECTION Π</text>')
    add(f'<line x1="686" y1="65" x2="822" y2="65" stroke="{C_RULE}" stroke-width="0.6"/>')

    bk, ek, rk, zk1 = (674.0, 132.0), (822.0, 100.0), (780.0, 93.0), (720.0, 114.0)
    add(f'<line x1="{bk[0]}" y1="{bk[1]}" x2="{ek[0]-6}" y2="{ek[1]+1.5}" stroke="{C_ACC}" stroke-width="1.45" stroke-dasharray="4.5 2.5" marker-end="url(#arr-accent)"/>')
    add(f'<line x1="{ek[0]}" y1="{ek[1]}" x2="{rk[0]+6}" y2="{rk[1]+1}" stroke="{C_SLATE}" stroke-width="2.0" marker-end="url(#arr-slate)"/>')
    add(f'<line x1="{bk[0]}" y1="{bk[1]}" x2="{zk1[0]-5}" y2="{zk1[1]+2}" stroke="{C_INK}" stroke-width="2.5" marker-end="url(#arr-ink)"/>')
    for (cx, cy, col) in [(bk[0], bk[1], C_MUTED), (ek[0], ek[1], C_ACC), (rk[0], rk[1], C_SLATE), (zk1[0], zk1[1], C_INK)]:
        add(f'<circle cx="{cx}" cy="{cy}" r="3.8" fill="{col}" stroke="#FFFFFF" stroke-width="0.8"/>')
    add(f'<text x="{bk[0]}" y="{bk[1]+16}" font-family="{F_MATH}" font-size="13.8" font-weight="700" fill="{C_BODY}" text-anchor="middle">z<tspan dy="-4" font-size="9.0">k</tspan></text>')
    add(f'<text x="{ek[0]+3}" y="{ek[1]+16}" font-family="{F_MATH}" font-size="13.8" font-weight="700" fill="{C_ACC}" text-anchor="middle">e<tspan dy="-4" font-size="9.0">k</tspan></text>')
    add(f'<text x="{rk[0]-5}" y="{rk[1]-6}" font-family="{F_MATH}" font-size="13.2" font-weight="700" fill="{C_SLATE}" text-anchor="end">r=Π<tspan dy="2.5" font-size="8.6" font-style="italic">Ft</tspan><tspan dy="-2.5">(e</tspan><tspan dy="-3.8" font-size="8.6">k</tspan><tspan dy="3.8">)</tspan></text>')
    add(f'<text x="{zk1[0]-5}" y="{zk1[1]-7}" font-family="{F_MATH}" font-size="13.8" font-weight="700" fill="{C_INK}" text-anchor="end">z<tspan dy="-4" font-size="9.0">k+1</tspan></text>')

    add(f'<rect x="640" y="154" width="228" height="74" fill="url(#chart-bg)" stroke="{C_RULE}" stroke-width="0.6"/>')
    add(
        f'<text x="754" y="177" font-family="{F_MATH}" font-size="12.8" fill="{C_INK}" text-anchor="middle">'
        f'Π<tspan dy="2.5" font-size="8.6" font-style="italic">Ft</tspan><tspan dy="-2.5">(z̃)=arg min</tspan>'
        f'<tspan dy="2.8" font-size="8.4" font-style="italic">z∈Ft</tspan><tspan dy="-2.8"> ½‖z−z̃‖</tspan>'
        f'<tspan dy="-4" font-size="8.2">2</tspan><tspan dy="6.5" dx="-4.8" font-size="8.2">2</tspan></text>'
    )
    add(f'<text x="754" y="200" font-family="{F_SANS}" font-size="10.6" font-weight="500" fill="{C_MUTED}" text-anchor="middle">Seabed &amp; Keep-Out +γ</text>')
    add('</g>')

    # ==========================================================================
    # TOP-RIGHT: QUANTITATIVE PAYOFF CARD (Illustrative Example Metric)
    # ==========================================================================
    px0, py0, pw, ph = 914.0, 18.0, 322.0, 198.0
    add(f'<rect x="{px0:.1f}" y="{py0+4:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="2.5" fill="#101826" fill-opacity="0.085" filter="url(#lift-lg)"/>')
    add(f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<line x1="{px0:.1f}" y1="{py0+0.9:.1f}" x2="{px0+pw:.1f}" y2="{py0+0.9:.1f}" stroke="{C_INK}" stroke-width="2.0"/>')
    add(f'<text x="{px0+14}" y="{py0+42}" font-family="{F_SERIF}" font-size="33.0" font-weight="600" fill="{C_INK}">−62%</text>')
    add(f'<text x="{px0+114}" y="{py0+27}" font-family="{F_SANS}" font-size="12.2" font-weight="600" fill="{C_INK}">Tracking Drift</text>')
    add(f'<text x="{px0+114}" y="{py0+42}" font-family="{F_SERIF}" font-size="11.6" font-style="italic" fill="{C_MUTED}">Safe SR vs. Current (m/s)</text>')

    gx0, gy0, gw, gh = px0 + 44.0, py0 + 58.0, 264.0, 108.0
    add(f'<rect x="{gx0}" y="{gy0}" width="{gw}" height="{gh}" rx="1.5" fill="url(#chart-bg)" stroke="#D5DCE4" stroke-width="0.65"/>')

    def c_xy(v_cur: float, sr: float) -> tuple[float, float]:
        lx = (v_cur - 0.15) / (1.08 - 0.15)
        ly = (sr - 45.0) / (108.0 - 45.0)
        return (gx0 + lx * gw, gy0 + gh - ly * gh)

    for sr_t in [100, 80, 60]:
        _, yt = c_xy(0.5, sr_t)
        add(f'<line x1="{gx0}" y1="{yt:.1f}" x2="{gx0+gw}" y2="{yt:.1f}" stroke="#D5DCE4" stroke-width="0.55" stroke-dasharray="2.5 2.5"/>')
        add(f'<text x="{gx0-6}" y="{yt+3.5:.1f}" font-family="{F_SANS}" font-size="10.6" fill="{C_MUTED}" text-anchor="end">{sr_t}%</text>')
    for vt in [0.2, 0.5, 0.8, 1.0]:
        xt, _ = c_xy(vt, 60)
        add(f'<text x="{xt:.1f}" y="{gy0+gh+16:.1f}" font-family="{F_SANS}" font-size="10.6" fill="{C_MUTED}" text-anchor="middle">{vt:.1f}</text>')

    ours = [c_xy(0.2, 100), c_xy(0.5, 98), c_xy(0.8, 96), c_xy(1.0, 94)]
    base = [c_xy(0.2, 95), c_xy(0.5, 82), c_xy(0.8, 66), c_xy(1.0, 52)]
    add(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in ours + list(reversed(base)))}" fill="{C_SLATE}" fill-opacity="0.075"/>')
    add(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in base)}" fill="none" stroke="{C_MUTED}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    add(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in ours)}" fill="none" stroke="{C_INK}" stroke-width="2.4"/>')
    for x, y in ours:
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{C_INK}" stroke="#FFFFFF" stroke-width="0.8"/>')
    for idx, (x, y) in enumerate(base):
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#FFFFFF" stroke="{C_ACC if idx == 3 else C_MUTED}" stroke-width="1.6"/>')
    add(f'<text x="{ours[1][0]-6:.1f}" y="{ours[1][1]+18:.1f}" font-family="{F_SANS}" font-size="11.0" font-weight="600" fill="{C_INK}">UW-MPC (Ours)</text>')
    add(f'<text x="{base[2][0]-10:.1f}" y="{base[2][1]+22:.1f}" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_ACC}" text-anchor="end">Nominal Baseline</text>')

    # Mid-Right: Placeholder Gallery Cards for Real Tank / Field Photos
    add('<rect x="974" y="250" width="258" height="176" rx="2.5" fill="#101826" fill-opacity="0.06" filter="url(#lift-md)"/>')
    add('<rect x="974" y="246" width="258" height="176" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add('<rect x="982" y="254" width="242" height="160" fill="url(#water-top-grad)" stroke="#B5C8D8" stroke-width="0.6"/>')
    add(f'<text x="1103" y="328" font-family="{F_SANS}" font-size="11.6" font-weight="600" letter-spacing="0.4" fill="{C_SLATE}" text-anchor="middle">TANK / FIELD PHOTO SLOT</text>')
    add(f'<text x="1103" y="348" font-family="{F_SERIF}" font-size="11.8" font-style="italic" fill="{C_MUTED}" text-anchor="middle">Embed PNG via &lt;image&gt; in white mat</text>')

    # ==========================================================================
    # BOTTOM MARGINALIA: CONSTRAINTS + THRUST ALLOCATION + CLOSED LOOP
    # ==========================================================================
    add(f'<line x1="36" y1="448" x2="36" y2="532" stroke="{C_INK}" stroke-width="1.8"/>')
    add(f'<text x="46" y="466" font-family="{F_SANS}" font-size="11.4" font-weight="600" letter-spacing="0.6" fill="{C_INK}">3D CONSTRAINTS  <tspan font-family="{F_SERIF}" font-weight="400" font-style="italic" letter-spacing="0" fill="{C_MUTED}">zero retraining</tspan></text>')
    add(f'<line x1="46" y1="476" x2="496" y2="476" stroke="{C_RULE}" stroke-width="0.6"/>')
    add(f'<text x="46" y="501" font-family="{F_MATH}" font-size="14.0" fill="{C_BODY}"><tspan font-family="{F_SANS}" font-size="11.2" font-weight="600" fill="{C_INK}">Seabed: </tspan>z<tspan dy="2.5" font-size="9.0">i</tspan><tspan dy="-2.5">≥z</tspan><tspan dy="2.5" font-size="9.0">bed</tspan><tspan dy="-2.5">+γ</tspan></text>')
    add(f'<text x="268" y="501" font-family="{F_MATH}" font-size="14.0" fill="{C_BODY}"><tspan font-family="{F_SANS}" font-size="11.2" font-weight="600" fill="{C_INK}">Thrusters: </tspan>‖<tspan font-weight="700" fill="{C_INK}">u</tspan><tspan dy="2.5" font-size="9.0">i</tspan><tspan dy="-2.5">‖</tspan><tspan dy="2.5" font-size="8.8">∞</tspan><tspan dy="-2.5">≤u</tspan><tspan dy="2.5" font-size="9.0">max</tspan></text>')
    add(f'<text x="46" y="528" font-family="{F_MATH}" font-size="14.0" fill="{C_BODY}"><tspan font-family="{F_SANS}" font-size="11.2" font-weight="600" fill="{C_ACC}">Keep-Out: </tspan>‖<tspan font-weight="700" fill="{C_INK}">p</tspan><tspan dy="2.5" font-size="9.0">i</tspan><tspan dy="-2.5">−</tspan><tspan font-weight="700" fill="{C_INK}">o</tspan><tspan dy="2.5" font-size="9.0">j</tspan><tspan dy="-2.5">‖</tspan><tspan dy="2.5" font-size="8.8">2</tspan><tspan dy="-2.5">≥r</tspan><tspan dy="2.5" font-size="9.0">j</tspan><tspan dy="-2.5">+γ</tspan></text>')

    # Bottom-right Thrust Allocation Plate
    add('<rect x="650" y="476" width="218" height="58" rx="2" fill="#101826" fill-opacity="0.06" filter="url(#lift-sm)"/>')
    add('<rect x="650" y="473" width="218" height="58" rx="2" fill="url(#chart-bg)" stroke="#C3CCD7" stroke-width="0.75"/>')
    add(f'<line x1="650" y1="473.8" x2="868" y2="473.8" stroke="{C_INK}" stroke-width="1.8"/>')
    add(f'<text x="759" y="492" font-family="{F_SANS}" font-size="10.8" font-weight="600" letter-spacing="0.7" fill="{C_INK}" text-anchor="middle">THRUST ALLOCATION</text>')
    add(
        f'<text x="759" y="520" font-family="{F_MATH}" font-size="15.4" font-weight="700" fill="{C_INK}" text-anchor="middle">'
        f'u<tspan dy="2.5" font-size="9.2" font-style="italic">t</tspan><tspan dy="-2.5">=B</tspan>'
        f'<tspan dy="-5" font-size="9.2">†</tspan><tspan dy="5" fill="{C_SLATE}">τ</tspan>'
        f'<tspan dy="2.5" font-size="9.2" fill="{C_SLATE}">0|t</tspan></text>'
    )
    add(f'<path d="M 870,502 Q 1102,502 1102,430" fill="none" stroke="{C_INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')

    # Closed-loop receding-horizon return rail
    add(
        f'<path d="M 1184,428 L 1184,548 Q 1184,564 1166,564 L 34,564 Q 16,564 16,548 L 16,132 Q 16,122 24,122" '
        f'fill="none" stroke="{C_BODY}" stroke-width="1.3" stroke-dasharray="5.5 3.5" marker-end="url(#arr-ink)"/>'
    )
    add('<rect x="444" y="549" width="344" height="28" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(
        f'<text x="616" y="568" font-family="{F_SANS}" font-size="12.2" font-weight="600" fill="{C_INK}" text-anchor="middle">'
        f'Closed Loop: <tspan font-family="{F_MATH}" font-weight="700" fill="{C_SLATE}" font-size="15.0">u</tspan><tspan dy="2.5" font-size="9.5" font-style="italic" fill="{C_SLATE}">t</tspan>'
        f'<tspan dy="-2.5"> → </tspan><tspan font-family="{F_MATH}" font-weight="700" font-size="15.0" fill="{C_INK}">x</tspan><tspan dy="2.5" font-size="9.5" font-style="italic" fill="{C_INK}">t+1</tspan>'
        f'<tspan dy="-2.5"> → replan</tspan></text>'
    )

    add("</svg>")
    return "\n".join(parts)


def main() -> None:
    fetch_fonts(FONT_DIR)
    svg_path = HERE / "underwater_example.svg"
    svg_path.write_text(build_svg(build_font_css([FONT_DIR])), encoding="utf-8")
    res = render_svg(svg_path, width_in=7.16, dpi=300)
    # Copy rendered PNG to committed preview.png
    preview_path = HERE / "preview.png"
    if res["png"]:
        Path(res["png"]).replace(preview_path)
    report = audit_svg(svg_path, target_width_in=7.16)
    print(f"Built {res['pdf']} ({res['pdf_bytes']:,} bytes) | Preview: {preview_path}")
    print(f"Readability audit: {report['status']} (min_primary_pt={report['min_primary_pt']} pt)")


if __name__ == "__main__":
    main()
