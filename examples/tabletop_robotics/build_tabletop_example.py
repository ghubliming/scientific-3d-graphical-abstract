"""Public Reference Example: 3D Isometric Tabletop Robotics Graphical Abstract.

Generic, public-safe demonstration of a 3D machined tabletop workspace with
translucent glass safety boundaries, precision-bezel optical zoom loupes, and
STIX Two Text/Math + IBM Plex Sans typography.

Run from anywhere:
    python examples/tabletop_robotics/build_tabletop_example.py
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
    PALETTE_MONOCHROME as PAL,
    build_font_css,
    core_defs_svg,
    draw_machined_cylinder,
    draw_precision_loupe,
    smooth_path,
)
from render_svg_to_pdf import render_svg

FONT_DIR = REPO_ROOT / "fonts"
W_PX, H_PX = 1260.0, 588.0


def build_svg(font_css: str) -> str:
    parts: list[str] = []
    add = parts.append

    C_INK, C_BODY, C_MUTED = PAL["ink"], PAL["body"], PAL["muted"]
    C_SLATE, C_ACC, C_RULE = PAL["slate"], PAL["accent"], PAL["rule"]

    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_PX:.0f} {H_PX:.0f}" width="{W_PX:.0f}" height="{H_PX:.0f}">')
    add(f"<style>{font_css}</style>")
    add(f"<defs>{core_defs_svg(accent=C_ACC, slate=C_SLATE)}")
    add("""
  <linearGradient id="table-bevel-l" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#DCE2EA"/><stop offset="100%" stop-color="#C8D0DC"/>
  </linearGradient>
  <linearGradient id="table-bevel-r" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#B4BECB"/><stop offset="100%" stop-color="#9CA8B8"/>
  </linearGradient>
  <clipPath id="clip-t1"><circle cx="480" cy="126" r="109.0"/></clipPath>
  <clipPath id="clip-t2"><circle cx="754" cy="130" r="115.0"/></clipPath>
</defs>""")

    add(f'<rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="#FFFFFF"/>')
    add(f'<rect x="26" y="14" width="2.8" height="22" fill="{C_INK}"/>')
    add(f'<rect x="30.8" y="14" width="1.2" height="22" fill="{C_SLATE}"/>')
    add(f'<text x="41" y="32" font-family="{F_SERIF}" font-size="22.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">SAFE-FLOW</text>')
    add(f'<text x="172" y="31" font-family="{F_SERIF}" font-size="12.6" font-style="italic" fill="{C_MUTED}">Constrained Generative Trajectory Planning on 3D Workspaces</text>')

    # 3D Isometric Machined Optical Tabletop
    box = IsometricBox(L=(240, 378), T=(556, 244), R=(878, 314), B=(584, 460), z_scale=100.0)
    L0, T0, R0, B0 = box.pt(0, 0), box.pt(0, 1), box.pt(1, 1), box.pt(1, 0)
    add('<polygon points="246,396 560,260 886,332 590,482" fill="#101826" fill-opacity="0.095" filter="url(#lift-lg)"/>')
    add(f'<polygon points="{L0[0]:.1f},{L0[1]:.1f} {B0[0]:.1f},{B0[1]:.1f} {B0[0]:.1f},{B0[1]+14:.1f} {L0[0]:.1f},{L0[1]+14:.1f}" fill="url(#table-bevel-l)" stroke="#8F9AA9" stroke-width="0.65"/>')
    add(f'<polygon points="{B0[0]:.1f},{B0[1]:.1f} {R0[0]:.1f},{R0[1]:.1f} {R0[0]:.1f},{R0[1]+14:.1f} {B0[0]:.1f},{B0[1]+14:.1f}" fill="url(#table-bevel-r)" stroke="#7A8696" stroke-width="0.65"/>')
    add(f'<polygon points="{L0[0]:.1f},{L0[1]:.1f} {T0[0]:.1f},{T0[1]:.1f} {R0[0]:.1f},{R0[1]:.1f} {B0[0]:.1f},{B0[1]:.1f}" fill="url(#table-surf)" stroke="#9DA8B6" stroke-width="0.75"/>')

    for k in range(1, 7):
        t = k / 7.0
        a1, a2 = box.pt(t, 0), box.pt(t, 1)
        b1, b2 = box.pt(0, t), box.pt(1, t)
        add(f'<line x1="{a1[0]:.1f}" y1="{a1[1]:.1f}" x2="{a2[0]:.1f}" y2="{a2[1]:.1f}" stroke="#C5CED9" stroke-width="0.5"/>')
        add(f'<line x1="{b1[0]:.1f}" y1="{b1[1]:.1f}" x2="{b2[0]:.1f}" y2="{b2[1]:.1f}" stroke="#C5CED9" stroke-width="0.5"/>')

    # Translucent glass exclusion wall + machined posts
    h1, h2 = box.pt(0.64, 0.96), box.pt(0.86, 0.04)
    c_tr, c_br = box.pt(0.98, 0.96), box.pt(0.98, 0.04)
    add(f'<polygon points="{h1[0]:.1f},{h1[1]:.1f} {c_tr[0]:.1f},{c_tr[1]:.1f} {c_br[0]:.1f},{c_br[1]:.1f} {h2[0]:.1f},{h2[1]:.1f}" fill="url(#accent-hatch)"/>')
    add(f'<polygon points="{h1[0]:.1f},{h1[1]:.1f} {h2[0]:.1f},{h2[1]:.1f} {h2[0]:.1f},{h2[1]-31:.1f} {h1[0]:.1f},{h1[1]-31:.1f}" fill="url(#glass-accent)" stroke="{C_ACC}" stroke-width="0.9"/>')
    for pu, pv in [(0.24, 0.72), (0.48, 0.72), (0.70, 0.72), (0.34, 0.48), (0.60, 0.48), (0.46, 0.28)]:
        px, py = box.pt(pu, pv)
        draw_machined_cylinder(add, px, py, rx=10.0, ry=4.8, h=22.0)

    raw = [box.pt(u, v) for u, v in [(0.47, 0.10), (0.58, 0.24), (0.69, 0.40), (0.76, 0.58), (0.75, 0.76)]]
    sel = [box.pt(u, v) for u, v in [(0.47, 0.10), (0.48, 0.22), (0.47, 0.36), (0.44, 0.51), (0.39, 0.66), (0.32, 0.89)]]
    add(f'<path d="{smooth_path(raw)}" fill="none" stroke="{C_ACC}" stroke-width="1.8" stroke-dasharray="5.5 3"/>')
    add(f'<path d="{smooth_path([(x+2.5, y+4.5) for x, y in sel[1:]])}" fill="none" stroke="#101824" stroke-width="3.2" stroke-opacity="0.14" filter="url(#ao-tight)"/>')
    add(f'<path d="{smooth_path(sel[1:])}" fill="none" stroke="{C_INK}" stroke-width="2.9" stroke-linecap="round"/>')
    add(f'<line x1="{sel[0][0]:.1f}" y1="{sel[0][1]:.1f}" x2="{sel[1][0]:.1f}" y2="{sel[1][1]+1:.1f}" stroke="{C_SLATE}" stroke-width="4.0" marker-end="url(#arr-slate)"/>')

    # Two precision optical zoom loupes
    draw_precision_loupe(add, 480.0, 126.0, 114.0, C_SLATE)
    add(f'<text x="480" y="46" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.9" fill="{C_INK}" text-anchor="middle">GENERATIVE MODEL</text>')
    add(f'<text x="480" y="130" font-family="{F_MATH}" font-size="14.5" fill="{C_BODY}" text-anchor="middle">ℒ = 𝔼‖<tspan font-weight="700" fill="{C_INK}">v</tspan><tspan dy="2.5" font-size="9.5">θ</tspan><tspan dy="-2.5"> − </tspan><tspan font-weight="700" fill="{C_INK}">d</tspan>‖<tspan dy="-4" font-size="9">2</tspan><tspan dy="6.5" dx="-5" font-size="9">2</tspan></text>')

    draw_precision_loupe(add, 754.0, 130.0, 120.0, C_INK)
    add(f'<text x="754" y="46" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.9" fill="{C_INK}" text-anchor="middle">CONSTRAINT PROJECTION</text>')
    add(f'<text x="754" y="132" font-family="{F_MATH}" font-size="14.5" fill="{C_BODY}" text-anchor="middle">Π<tspan dy="2.5" font-size="9.5" font-style="italic">F</tspan><tspan dy="-2.5">(z̃) = arg min ½‖z−z̃‖</tspan><tspan dy="-4" font-size="9">2</tspan><tspan dy="6.5" dx="-5" font-size="9">2</tspan></text>')

    add("</svg>")
    return "\n".join(parts)


def main() -> None:
    fetch_fonts(FONT_DIR)
    svg_path = HERE / "tabletop_example.svg"
    svg_path.write_text(build_svg(build_font_css([FONT_DIR])), encoding="utf-8")
    res = render_svg(svg_path, width_in=7.16, dpi=300)
    preview_path = HERE / "preview.png"
    if res["png"]:
        Path(res["png"]).replace(preview_path)
    report = audit_svg(svg_path, target_width_in=7.16)
    print(f"Built {res['pdf']} ({res['pdf_bytes']:,} bytes) | Preview: {preview_path}")
    print(f"Readability audit: {report['status']} (min_primary_pt={report['min_primary_pt']} pt)")


if __name__ == "__main__":
    main()
