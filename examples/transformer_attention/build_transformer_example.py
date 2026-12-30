"""Cross-Domain Demonstration (Workflow v2): 3D Isometric Transformer Architecture
("Attention Is All You Need", Vaswani et al., NeurIPS 2017).

Applies all four Workflow-v2 design & layout laws:
  1. Single-Polarity Accent Encoding: Oxford Carmine (#9F252B) is reserved *strictly*
     for blocked/bottleneck semantics (Decoder -inf causal mask, Mask gate, Recurrent O(n)
     sequential bottleneck). Winning metrics (O(1), 28.4 BLEU) and argmax outputs use
     Obsidian Ink (#15181D) + Steel-Slate (#2B4861).
  2. Two-Idiom Container Budget: Strictly (a) two tethered circular optical zoom loupes
     magnifying target reticles on the 3D Encoder/Decoder attention slabs, and (b) one
     unified top-ruled hairline plate style (rx=2, 16 px padding) for all side panels.
  3. Circle-Chord & Arrow-Halo Hygiene: All loupe typography stays >= 14 px inside the
     curved inner bezel (verified by check_readability.py v2), and inline tower labels
     sit on crisp white halo pills clear of vertical connectors.
  4. Cognitive Spatial Grouping: Mechanism/input panels sit on the left adjacent to the
     Encoder (+ node & Self-Attention), while Theoretical (Table 1) + Empirical (Table 2)
     payoffs group together in one unified Evaluation plate on the bottom-right.

Run:
    python examples/transformer_attention/build_transformer_example.py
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
    PALETTE_MONOCHROME as PAL,
    build_font_css,
    core_defs_svg,
    draw_precision_loupe,
    smooth_path,
)
from render_svg_to_pdf import render_svg

FONT_DIR = REPO_ROOT / "fonts"
# Exact two-column figure* aspect: 1260 x 620 px -> 7.16 in x 3.523 in (~2.03:1)
W_PX, H_PX = 1260.0, 620.0


def iso_slab_pts(cx: float, cy: float, rx: float, ry: float, th: float) -> tuple[str, str, str, str]:
    top = f"{cx - rx:.1f},{cy:.1f} {cx:.1f},{cy - ry:.1f} {cx + rx:.1f},{cy:.1f} {cx:.1f},{cy + ry:.1f}"
    left = f"{cx - rx:.1f},{cy:.1f} {cx:.1f},{cy + ry:.1f} {cx:.1f},{cy + ry + th:.1f} {cx - rx:.1f},{cy + th:.1f}"
    right = f"{cx:.1f},{cy + ry:.1f} {cx + rx:.1f},{cy:.1f} {cx + rx:.1f},{cy + th:.1f} {cx:.1f},{cy + ry + th:.1f}"
    sh = f"{cx - rx + 4:.1f},{cy + th + 6:.1f} {cx + 4:.1f},{cy - ry + th + 6:.1f} {cx + rx + 4:.1f},{cy + th + 6:.1f} {cx + 4:.1f},{cy + ry + th + 6:.1f}"
    return top, left, right, sh


def draw_iso_slab(
    add,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    th: float,
    top_fill: str,
    left_fill: str,
    right_fill: str,
    stroke: str = "#8B97A6",
    shadow: bool = True,
    opacity: float = 1.0,
) -> None:
    top, left, right, sh = iso_slab_pts(cx, cy, rx, ry, th)
    op_attr = f' opacity="{opacity:.2f}"' if opacity < 0.999 else ""
    add(f"<g{op_attr}>")
    if shadow:
        add(f'<polygon points="{sh}" fill="#101826" fill-opacity="0.085" filter="url(#lift-sm)"/>')
    add(f'<polygon points="{left}" fill="{left_fill}" stroke="{stroke}" stroke-width="0.6"/>')
    add(f'<polygon points="{right}" fill="{right_fill}" stroke="{stroke}" stroke-width="0.6"/>')
    add(f'<polygon points="{top}" fill="{top_fill}" stroke="{stroke}" stroke-width="0.7"/>')
    add(f'<polyline points="{cx - rx + 1:.1f},{cy:.1f} {cx:.1f},{cy - ry + 0.8:.1f} {cx + rx - 1:.1f},{cy:.1f}" fill="none" stroke="#FFFFFF" stroke-width="0.8" stroke-opacity="0.78"/>')
    add("</g>")


def draw_mini_attn_matrix(add, cx: float, cy: float, rx: float, ry: float, masked: bool = False) -> None:
    """Project a 5x5 attention weight matrix onto an isometric 3D diamond slab."""
    n = 5
    weights = [
        [0.85, 0.25, 0.15, 0.10, 0.08],
        [0.35, 0.78, 0.30, 0.14, 0.10],
        [0.18, 0.42, 0.82, 0.28, 0.12],
        [0.12, 0.22, 0.48, 0.80, 0.32],
        [0.10, 0.15, 0.25, 0.44, 0.88],
    ]

    def mpt(u: float, v: float) -> tuple[float, float]:
        du, dv = u - 0.5, v - 0.5
        return (cx + (du + dv) * rx, cy + (du - dv) * ry)

    for i in range(n):
        for j in range(n):
            u0, u1 = i / n, (i + 1) / n
            v0, v1 = j / n, (j + 1) / n
            p00, p10, p11, p01 = mpt(u0, v0), mpt(u1, v0), mpt(u1, v1), mpt(u0, v1)
            pts = f"{p00[0]:.1f},{p00[1]:.1f} {p10[0]:.1f},{p10[1]:.1f} {p11[0]:.1f},{p11[1]:.1f} {p01[0]:.1f},{p01[1]:.1f}"
            if masked and j > i:
                add(f'<polygon points="{pts}" fill="{PAL["accent"]}" fill-opacity="0.22" stroke="{PAL["accent"]}" stroke-width="0.45" stroke-opacity="0.65"/>')
            else:
                w = weights[i][j]
                add(f'<polygon points="{pts}" fill="{PAL["slate"]}" fill-opacity="{0.10 + 0.68 * w:.2f}" stroke="#FFFFFF" stroke-width="0.45" stroke-opacity="0.6"/>')


def draw_unified_plate(add, x: float, y: float, w: float, h: float, top_col: str) -> None:
    """Single consistent editorial container idiom across the entire figure (rx=2, 0.75px border, 1.8px top rule)."""
    add(f'<rect x="{x:.1f}" y="{y + 3.5:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2.5" fill="#101826" fill-opacity="0.065" filter="url(#lift-md)"/>')
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<line x1="{x:.1f}" y1="{y + 0.9:.1f}" x2="{x + w:.1f}" y2="{y + 0.9:.1f}" stroke="{top_col}" stroke-width="1.9"/>')


def draw_halo_label(add, cx: float, y: float, text: str, col: str, w: float = 166.0, size: float = 11.2) -> None:
    """Render an inline tower label with a tight white halo mask so vertical connectors never cut through glyphs."""
    add(f'<rect x="{cx - w / 2:.1f}" y="{y - 11.5:.1f}" width="{w:.1f}" height="15.5" rx="2" fill="#FFFFFF" fill-opacity="0.92"/>')
    add(f'<text x="{cx:.1f}" y="{y:.1f}" font-family="{F_SANS}" font-size="{size}" font-weight="600" fill="{col}" text-anchor="middle">{text}</text>')


def build_svg(font_css: str) -> str:
    parts: list[str] = []
    add = parts.append

    C_INK = PAL["ink"]
    C_BODY = PAL["body"]
    C_MUTED = PAL["muted"]
    C_SLATE = PAL["slate"]
    C_ACC = PAL["accent"]   # STRICTLY constraints / masks (-inf) / sequential O(n) bottleneck!
    C_RULE = PAL["rule"]
    C_RULE_L = PAL["rule_light"]

    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {W_PX:.0f} {H_PX:.0f}" width="{W_PX:.0f}" height="{H_PX:.0f}">'
    )
    add(f"<style>{font_css}</style>")
    add(f"""<defs>
{core_defs_svg(accent=C_ACC, slate=C_SLATE)}
  <linearGradient id="slab-top-light" x1="10%" y1="0%" x2="90%" y2="100%">
    <stop offset="0%" stop-color="#FFFFFF"/><stop offset="55%" stop-color="#F2F5F9"/><stop offset="100%" stop-color="#E3E9F0"/>
  </linearGradient>
  <linearGradient id="slab-top-slate" x1="10%" y1="0%" x2="90%" y2="100%">
    <stop offset="0%" stop-color="#EDF3F8"/><stop offset="60%" stop-color="#DCE6F0"/><stop offset="100%" stop-color="#C9D7E5"/>
  </linearGradient>
  <linearGradient id="slab-bevel-l" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#D7DFE9"/><stop offset="100%" stop-color="#C2CCD8"/>
  </linearGradient>
  <linearGradient id="slab-bevel-r" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#AEBAC8"/><stop offset="100%" stop-color="#94A3B4"/>
  </linearGradient>
  <linearGradient id="slab-slate-l" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#B9C9DA"/><stop offset="100%" stop-color="#9EB4CB"/>
  </linearGradient>
  <linearGradient id="slab-slate-r" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#849EB8"/><stop offset="100%" stop-color="#6B87A3"/>
  </linearGradient>
  <linearGradient id="slab-carm-top" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#FCF4F4"/><stop offset="100%" stop-color="#F5E3E4"/>
  </linearGradient>
  <linearGradient id="cone-l" x1="100%" y1="60%" x2="0%" y2="40%">
    <stop offset="0%" stop-color="{C_SLATE}" stop-opacity="0.11"/><stop offset="100%" stop-color="{C_SLATE}" stop-opacity="0.01"/>
  </linearGradient>
  <linearGradient id="cone-r" x1="0%" y1="60%" x2="100%" y2="40%">
    <stop offset="0%" stop-color="{C_SLATE}" stop-opacity="0.11"/><stop offset="100%" stop-color="{C_SLATE}" stop-opacity="0.01"/>
  </linearGradient>
  <pattern id="micro-dots" width="18" height="18" patternUnits="userSpaceOnUse">
    <circle cx="9" cy="9" r="0.65" fill="#B6C0CC" fill-opacity="0.36"/>
  </pattern>
  <mask id="fade-dots">
    <radialGradient id="dot-mask-g" cx="50%" cy="54%" r="44%">
      <stop offset="0%" stop-color="#FFFFFF"/><stop offset="72%" stop-color="#FFFFFF" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#000000"/>
    </radialGradient>
    <rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="url(#dot-mask-g)"/>
  </mask>
  <clipPath id="clip-l1"><circle cx="144" cy="172" r="109.0"/></clipPath>
  <clipPath id="clip-l2"><circle cx="1116" cy="172" r="109.0"/></clipPath>
</defs>""")

    # ==========================================================================
    # LAYER 0 & 1: GALLERY WHITE CANVAS + SINGLE-LINE MONOGRAPH MASTHEAD
    # ==========================================================================
    add(f'<rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="#FFFFFF"/>')
    add(f'<rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="url(#micro-dots)" mask="url(#fade-dots)"/>')

    # Masthead uses Obsidian + Steel-Slate (Carmine reserved strictly for mask/bottleneck!)
    add(f'<rect x="24" y="14" width="2.8" height="22" fill="{C_INK}"/>')
    add(f'<rect x="28.8" y="14" width="1.2" height="22" fill="{C_SLATE}"/>')
    add(f'<text x="39" y="32" font-family="{F_SERIF}" font-size="22.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">TRANSFORMER</text>')
    add(f'<text x="218" y="31" font-family="{F_SERIF}" font-size="12.6" font-style="italic" fill="{C_MUTED}">Attention Is All You Need  ·  Vaswani et al. (2017)</text>')

    # ==========================================================================
    # LAYER 2: HERO TWIN 3D ISOMETRIC ARCHITECTURE TOWERS (CENTER, x=304..916)
    # Encoder Tower center x = 446 | Decoder Tower center x = 768
    # ==========================================================================
    enc_x, dec_x = 446.0, 768.0

    # Reticle positions on the 3D Attention slabs (tethering Left & Right Optical Loupes!)
    enc_ret = (388.0, 366.0)
    dec_ret = (824.0, 304.0)

    # Silky fading optical projection cones (drawn behind towers & loupes!)
    add(f'<polygon points="{enc_ret[0]-6:.1f},{enc_ret[1]-8:.1f} 198,256 238,108 {enc_ret[0]+8:.1f},{enc_ret[1]+6:.1f}" fill="url(#cone-l)"/>')
    add(f'<line x1="{enc_ret[0]-6:.1f}" y1="{enc_ret[1]-8:.1f}" x2="198" y2="256" stroke="#9AA5B4" stroke-width="0.65" stroke-dasharray="3 2.5"/>')
    add(f'<line x1="{enc_ret[0]+8:.1f}" y1="{enc_ret[1]+6:.1f}" x2="238" y2="108" stroke="#9AA5B4" stroke-width="0.65" stroke-dasharray="3 2.5"/>')

    add(f'<polygon points="{dec_ret[0]-8:.1f},{dec_ret[1]+6:.1f} 1020,110 1058,256 {dec_ret[0]+6:.1f},{dec_ret[1]-8:.1f}" fill="url(#cone-r)"/>')
    add(f'<line x1="{dec_ret[0]-8:.1f}" y1="{dec_ret[1]+6:.1f}" x2="1020" y2="110" stroke="#9AA5B4" stroke-width="0.65" stroke-dasharray="3 2.5"/>')
    add(f'<line x1="{dec_ret[0]+6:.1f}" y1="{dec_ret[1]-8:.1f}" x2="1058" y2="256" stroke="#9AA5B4" stroke-width="0.65" stroke-dasharray="3 2.5"/>')

    # Soft ground shadows under both towers
    add(f'<ellipse cx="{enc_x:.0f}" cy="566" rx="126" ry="28" fill="#101826" fill-opacity="0.085" filter="url(#lift-lg)"/>')
    add(f'<ellipse cx="{dec_x:.0f}" cy="566" rx="126" ry="28" fill="#101826" fill-opacity="0.085" filter="url(#lift-lg)"/>')

    # --- ENCODER TOWER (Left-Center, x=446) ---
    draw_iso_slab(add, enc_x, 538, 104, 32, 11, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    for ti in range(-2, 3):
        tx = enc_x + ti * 23
        add(f'<rect x="{tx - 5.5:.1f}" y="529" width="11" height="15" rx="1.5" fill="{C_SLATE}" fill-opacity="{0.22 + (ti+2)*0.12:.2f}" stroke="{C_SLATE}" stroke-width="0.55"/>')
    add(f'<text x="{enc_x:.0f}" y="592" font-family="{F_SANS}" font-size="11.4" font-weight="600" letter-spacing="0.4" fill="{C_INK}" text-anchor="middle">INPUT EMBEDDING</text>')
    add(f'<text x="{enc_x:.0f}" y="608" font-family="{F_SERIF}" font-size="11.4" font-style="italic" fill="{C_MUTED}" text-anchor="middle">x<tspan dy="2" font-size="8.4">1</tspan><tspan dy="-2"> … x</tspan><tspan dy="2" font-size="8.4">n</tspan><tspan dy="-2">  (source tokens)</tspan></text>')

    add(f'<line x1="{enc_x:.0f}" y1="522" x2="{enc_x:.0f}" y2="498" stroke="{C_INK}" stroke-width="1.4"/>')
    add(f'<circle cx="{enc_x:.0f}" cy="488" r="10.5" fill="#FFFFFF" stroke="{C_INK}" stroke-width="1.25"/>')
    add(f'<text x="{enc_x:.0f}" y="493" font-family="{F_MATH}" font-size="15.0" font-weight="700" fill="{C_INK}" text-anchor="middle">+</text>')
    add(f'<line x1="{enc_x:.0f}" y1="477" x2="{enc_x:.0f}" y2="448" stroke="{C_INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')

    # Encoder N=6 Architectural Stack Frame
    add('<rect x="314" y="132" width="264" height="312" rx="3" fill="#F4F7FA" fill-opacity="0.46" stroke="#BDC7D4" stroke-width="0.8" stroke-dasharray="5 3.5"/>')
    add(f'<text x="326" y="152" font-family="{F_SANS}" font-size="11.2" font-weight="600" letter-spacing="0.7" fill="{C_INK}">ENCODER</text>')
    add(f'<text x="566" y="152" font-family="{F_MATH}" font-size="13.6" font-weight="700" fill="{C_SLATE}" text-anchor="end">N = 6×</text>')

    # Ghosted lower stack echo slabs
    draw_iso_slab(add, enc_x, 420, 104, 28, 6, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)", shadow=False, opacity=0.45)
    draw_iso_slab(add, enc_x, 406, 104, 28, 6, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)", shadow=False, opacity=0.68)

    # Encoder Sub-layer 1: Multi-Head Self-Attention (y=372)
    draw_iso_slab(add, enc_x, 372, 110, 35, 12, "url(#slab-top-slate)", "url(#slab-slate-l)", "url(#slab-slate-r)")
    draw_mini_attn_matrix(add, enc_x, 372, 54, 18, masked=False)
    add(f'<circle cx="{enc_ret[0]:.1f}" cy="{enc_ret[1]:.1f}" r="12.0" fill="none" stroke="{C_SLATE}" stroke-width="1.15" stroke-dasharray="3 2"/>')

    # Connector up to Add & Norm 1 + halo-masked label (zero arrow collision!)
    add(f'<line x1="{enc_x:.0f}" y1="337" x2="{enc_x:.0f}" y2="306" stroke="{C_INK}" stroke-width="1.35"/>')
    draw_halo_label(add, enc_x, 326, "Multi-Head Self-Attention", C_SLATE, w=158.0)

    # Encoder Add & Norm 1 (y=280) + left residual bypass arc
    add(f'<path d="M 334,392 C 296,368 296,300 348,282" fill="none" stroke="{C_BODY}" stroke-width="1.3" marker-end="url(#arr-ink)"/>')
    add(f'<text x="299" y="340" font-family="{F_SANS}" font-size="10.6" font-weight="500" fill="{C_MUTED}" text-anchor="end">Res</text>')
    draw_iso_slab(add, enc_x, 278, 88, 21, 8, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{enc_x:.0f}" y="282" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_INK}" text-anchor="middle">Add &amp; Norm</text>')

    # Encoder Sub-layer 2: Position-Wise FFN (y=220)
    add(f'<line x1="{enc_x:.0f}" y1="257" x2="{enc_x:.0f}" y2="244" stroke="{C_INK}" stroke-width="1.35" marker-end="url(#arr-ink)"/>')
    draw_iso_slab(add, enc_x, 220, 104, 29, 10, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{enc_x:.0f}" y="218" font-family="{F_SANS}" font-size="11.2" font-weight="600" fill="{C_INK}" text-anchor="middle">Feed-Forward (FFN)</text>')
    add(f'<text x="{enc_x:.0f}" y="234" font-family="{F_MATH}" font-size="11.4" fill="{C_MUTED}" text-anchor="middle">ReLU(xW<tspan dy="2" font-size="8.0">1</tspan><tspan dy="-2">+b</tspan><tspan dy="2" font-size="8.0">1</tspan><tspan dy="-2">)W</tspan><tspan dy="2" font-size="8.0">2</tspan></text>')

    # Encoder Top Add & Norm 2 (y=166)
    add(f'<path d="M 340,244 C 300,228 300,182 352,168" fill="none" stroke="{C_BODY}" stroke-width="1.3" marker-end="url(#arr-ink)"/>')
    draw_iso_slab(add, enc_x, 166, 88, 20, 8, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{enc_x:.0f}" y="170" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_INK}" text-anchor="middle">Add &amp; Norm</text>')

    # --- DECODER TOWER (Right-Center, x=768) ---
    draw_iso_slab(add, dec_x, 538, 104, 32, 11, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    for ti in range(-2, 3):
        tx = dec_x + ti * 23
        # Active latest token in Obsidian Ink (NOT Carmine — preserves strict single-polarity color coding!)
        col_t = C_INK if ti == 2 else C_SLATE
        op_t = 0.78 if ti == 2 else (0.20 + (ti + 2) * 0.11)
        add(f'<rect x="{tx - 5.5:.1f}" y="529" width="11" height="15" rx="1.5" fill="{col_t}" fill-opacity="{op_t:.2f}" stroke="{col_t}" stroke-width="0.55"/>')
    add(f'<text x="{dec_x:.0f}" y="592" font-family="{F_SANS}" font-size="11.4" font-weight="600" letter-spacing="0.4" fill="{C_INK}" text-anchor="middle">OUTPUT EMBEDDING</text>')
    add(f'<text x="{dec_x:.0f}" y="608" font-family="{F_SERIF}" font-size="11.4" font-style="italic" fill="{C_MUTED}" text-anchor="middle">y<tspan dy="2" font-size="8.4">1</tspan><tspan dy="-2"> … y</tspan><tspan dy="2" font-size="8.4">t−1</tspan><tspan dy="-2">  (shifted right)</tspan></text>')

    add(f'<line x1="{dec_x:.0f}" y1="522" x2="{dec_x:.0f}" y2="498" stroke="{C_INK}" stroke-width="1.4"/>')
    add(f'<circle cx="{dec_x:.0f}" cy="488" r="10.5" fill="#FFFFFF" stroke="{C_INK}" stroke-width="1.25"/>')
    add(f'<text x="{dec_x:.0f}" y="493" font-family="{F_MATH}" font-size="15.0" font-weight="700" fill="{C_INK}" text-anchor="middle">+</text>')
    add(f'<line x1="{dec_x:.0f}" y1="477" x2="{dec_x:.0f}" y2="454" stroke="{C_INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')

    # Decoder N=6 Architectural Stack Frame
    add('<rect x="636" y="132" width="264" height="324" rx="3" fill="#F4F7FA" fill-opacity="0.46" stroke="#BDC7D4" stroke-width="0.8" stroke-dasharray="5 3.5"/>')
    add(f'<text x="648" y="152" font-family="{F_SANS}" font-size="11.2" font-weight="600" letter-spacing="0.7" fill="{C_INK}">DECODER</text>')
    add(f'<text x="888" y="152" font-family="{F_MATH}" font-size="13.6" font-weight="700" fill="{C_SLATE}" text-anchor="end">N = 6×</text>')

    draw_iso_slab(add, dec_x, 438, 104, 26, 6, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)", shadow=False, opacity=0.50)

    # Decoder Sub-layer 1: MASKED Multi-Head Self-Attention (y=410) — Carmine = Causal Block (-inf)!
    draw_iso_slab(add, dec_x, 410, 110, 33, 11, "url(#slab-carm-top)", "#E6C7C9", "#CFA4A7", stroke=C_ACC)
    draw_mini_attn_matrix(add, dec_x, 410, 54, 17, masked=True)

    # Generous vertical gap + white halo backing pill so arrow NEVER slices through letters!
    add(f'<line x1="{dec_x:.0f}" y1="376" x2="{dec_x:.0f}" y2="338" stroke="{C_INK}" stroke-width="1.35" marker-end="url(#arr-ink)"/>')
    draw_halo_label(add, dec_x, 366, "Masked Self-Attention (−∞)", C_ACC, w=168.0)

    add('<rect x="780" y="338" width="22" height="17" rx="2" fill="#FFFFFF" stroke="#BFC8D4" stroke-width="0.65"/>')
    add(f'<text x="791" y="350.5" font-family="{F_MATH}" font-size="13.0" font-weight="700" fill="{C_SLATE}" text-anchor="middle">Q</text>')

    # Decoder Sub-layer 2: Cross-Attention (y=302) + target reticle for Right Loupe 2!
    draw_iso_slab(add, dec_x, 302, 110, 31, 11, "url(#slab-top-slate)", "url(#slab-slate-l)", "url(#slab-slate-r)")
    draw_mini_attn_matrix(add, dec_x, 302, 50, 15.5, masked=False)
    add(f'<circle cx="{dec_ret[0]:.1f}" cy="{dec_ret[1]:.1f}" r="12.0" fill="none" stroke="{C_INK}" stroke-width="1.15" stroke-dasharray="3 2"/>')

    # Connector up to FFN + white halo backing pill on Cross-Attn label (ZERO arrow/bevel collision!)
    add(f'<line x1="{dec_x:.0f}" y1="270" x2="{dec_x:.0f}" y2="246" stroke="{C_INK}" stroke-width="1.35" marker-end="url(#arr-ink)"/>')
    draw_halo_label(add, dec_x, 263, "Encoder–Decoder Cross-Attn", C_SLATE, w=172.0)

    # Decoder Sub-layer 3: Position-Wise FFN (y=214)
    draw_iso_slab(add, dec_x, 214, 100, 25, 9, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{dec_x:.0f}" y="218" font-family="{F_SANS}" font-size="11.2" font-weight="600" fill="{C_INK}" text-anchor="middle">Feed-Forward + Norm</text>')

    # Decoder Top Add & Norm (y=166)
    draw_iso_slab(add, dec_x, 166, 86, 19, 8, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{dec_x:.0f}" y="170" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_INK}" text-anchor="middle">Add &amp; Norm</text>')

    # --- ELEVATED 3D CROSS-ATTENTION BRIDGE (Encoder Top -> Decoder Cross-Attn K, V) ---
    add(
        f'<path d="M {enc_x:.0f},145 L {enc_x:.0f},112 C {enc_x:.0f},100 {enc_x+10:.0f},96 {enc_x+26:.0f},96 '
        f'L 586,96 C 602,96 610,104 610,120 L 610,296 C 610,308 620,314 638,314 L 656,314" '
        f'fill="none" stroke="{C_INK}" stroke-width="2.3" stroke-linecap="round" marker-end="url(#arr-ink)"/>'
    )
    add(
        f'<path d="M {enc_x:.0f},118 C {enc_x:.0f},108 {enc_x+10:.0f},104 {enc_x+26:.0f},104 '
        f'L 580,104 C 596,104 603,112 603,126 L 603,290 C 603,300 614,306 638,306 L 656,306" '
        f'fill="none" stroke="{C_SLATE}" stroke-width="1.45" stroke-dasharray="4.5 2.5" marker-end="url(#arr-slate)"/>'
    )
    add('<rect x="576" y="192" width="60" height="24" rx="2" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75" filter="url(#lift-sm)"/>')
    add('<rect x="576" y="192" width="60" height="24" rx="2" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<text x="606" y="209" font-family="{F_MATH}" font-size="14.4" font-weight="700" fill="{C_INK}" text-anchor="middle">K, V</text>')

    # --- TOP OUTPUT HEAD: LINEAR + SOFTMAX (Unified Plate Idiom + Obsidian Argmax!) ---
    add(f'<line x1="{dec_x:.0f}" y1="146" x2="{dec_x:.0f}" y2="112" stroke="{C_INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')
    draw_unified_plate(add, 656.0, 38.0, 224.0, 68.0, C_INK)
    add(f'<text x="672" y="59" font-family="{F_SANS}" font-size="10.8" font-weight="600" letter-spacing="0.6" fill="{C_INK}">LINEAR + SOFTMAX</text>')
    add(
        f'<text x="672" y="84" font-family="{F_MATH}" font-size="13.8" fill="{C_BODY}">'
        f'P(y<tspan dy="2.5" font-size="9.0" font-style="italic">t</tspan><tspan dy="-2.5"> | y</tspan>'
        f'<tspan dy="2.5" font-size="9.0" font-style="italic">&lt;t</tspan><tspan dy="-2.5">, x)</tspan></text>'
    )
    # Argmax bar in authoritative Obsidian Ink (NOT Carmine!)
    probs = [0.18, 0.10, 0.88, 0.24, 0.14, 0.08]
    for bi, pv in enumerate(probs):
        bx = 794 + bi * 12.2
        bh = pv * 38.0
        bcol = C_INK if bi == 2 else C_SLATE
        add(f'<rect x="{bx:.1f}" y="{95 - bh:.1f}" width="8.2" height="{bh:.1f}" rx="1" fill="{bcol}" fill-opacity="{0.92 if bi == 2 else 0.30}"/>')
    add('<line x1="790" y1="95.5" x2="868" y2="95.5" stroke="#9AA5B4" stroke-width="0.7"/>')

    # ==========================================================================
    # LAYER 3: LEFT MECHANISM COLUMN (LOUPE 1 + UNIFIED POSITIONAL ENCODING PLATE)
    # Physically adjacent to the Encoder layers they explain!
    # ==========================================================================
    # --- LOUPE 1 (Top-Left, cx=144, cy=172, r=114): SCALED DOT-PRODUCT ATTENTION ---
    l1x, l1y, l1r = 144.0, 172.0, 114.0
    draw_precision_loupe(add, l1x, l1y, l1r, C_SLATE)
    add('<g clip-path="url(#clip-l1)">')
    # Placed at dy=-64 inside r_inner=109 -> >30 px radial bezel clearance!
    add(f'<text x="{l1x:.0f}" y="108" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.8" fill="{C_INK}" text-anchor="middle">DOT-PRODUCT</text>')
    add(f'<line x1="88" y1="115" x2="200" y2="115" stroke="{C_RULE}" stroke-width="0.6"/>')

    # 4 compact operator steps sitting squarely across the widest equator chord (dy=-34..-12)
    steps = [
        (78, "QK⊤", C_SLATE, "#EDF3F8"),
        (122, "÷√dₖ", C_BODY, "#F4F6F9"),
        (166, "Mask", C_ACC, "#FCF4F4"),     # Carmine = causal -inf block!
        (210, "Soft·V", C_INK, "#EDF3F8"),
    ]
    for sx, slbl, scol, sbg in steps:
        add(f'<rect x="{sx - 19}" y="128" width="38" height="22" rx="2" fill="{sbg}" stroke="{scol}" stroke-width="0.7"/>')
        add(f'<text x="{sx}" y="142.5" font-family="{F_SANS}" font-size="10.5" font-weight="600" fill="{scol}" text-anchor="middle">{slbl}</text>')
    for ax in [97, 141, 185]:
        add(f'<line x1="{ax}" y1="139" x2="{ax + 6}" y2="139" stroke="{C_BODY}" stroke-width="1.05"/>')

    add('<rect x="52" y="162" width="184" height="72" rx="1.5" fill="url(#chart-bg)" stroke="#D5DCE4" stroke-width="0.6"/>')
    add(
        f'<text x="{l1x:.0f}" y="189" font-family="{F_MATH}" font-size="14.0" fill="{C_INK}" text-anchor="middle">'
        f'softmax(<tspan font-weight="700">Q</tspan><tspan font-weight="700">K</tspan>'
        f'<tspan dy="-4.5" font-size="8.8">⊤</tspan><tspan dy="4.5">/√d</tspan>'
        f'<tspan dy="2.5" font-size="9.0" font-style="italic">k</tspan><tspan dy="-2.5">)</tspan>'
        f'<tspan font-weight="700">V</tspan></text>'
    )
    add(f'<text x="{l1x:.0f}" y="216" font-family="{F_SERIF}" font-size="11.4" font-style="italic" fill="{C_MUTED}" text-anchor="middle">1/√d<tspan dy="2" font-size="8.2">k</tspan><tspan dy="-2"> scales dot products</tspan></text>')
    add('</g>')

    # --- BOTTOM-LEFT UNIFIED PLATE: POSITIONAL ENCODING + MODEL SPECS ---
    # Sits right next to Encoder (+) node (direct horizontal feed, 16 px padding!)
    draw_unified_plate(add, 24.0, 314.0, 240.0, 280.0, C_INK)
    add(f'<text x="40" y="338" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">POSITIONAL ENCODING</text>')
    add(f'<line x1="40" y1="347" x2="248" y2="347" stroke="{C_RULE_L}" stroke-width="0.7"/>')

    # Computed multi-frequency sinusoids (monochrome/slate tones — NO Carmine here!)
    add('<rect x="40" y="357" width="208" height="86" rx="1.5" fill="url(#chart-bg)" stroke="#D5DCE4" stroke-width="0.6"/>')
    freqs = [(0.16, C_INK, 1.65, 376), (0.09, C_SLATE, 1.45, 396), (0.045, "#5E7B94", 1.25, 415), (0.022, "#8799AB", 1.2, 431)]
    for freq, col, sw, base_y in freqs:
        pts_w = [(44.0 + step * (200.0 / 48.0), base_y + 8.5 * math.sin(step * freq * 3.14159)) for step in range(49)]
        add(f'<path d="{smooth_path(pts_w)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-opacity="0.88"/>')
    add(f'<text x="45" y="369" font-family="{F_SANS}" font-size="10.5" fill="{C_MUTED}">dim 2i</text>')
    add(f'<text x="243" y="439" font-family="{F_SANS}" font-size="10.5" fill="{C_MUTED}" text-anchor="end">pos →</text>')

    add(
        f'<text x="144" y="468" font-family="{F_MATH}" font-size="13.8" fill="{C_INK}" text-anchor="middle">'
        f'PE<tspan dy="2.5" font-size="8.8" font-style="italic">(pos,2i)</tspan><tspan dy="-2.5"> = sin(pos / 10</tspan>'
        f'<tspan dy="-4" font-size="8.6">4·2i/d</tspan><tspan dy="4">)</tspan></text>'
    )

    # Direct clean horizontal connector into Encoder (+) node at y=488!
    add(f'<path d="M 264,488 L 433,488" fill="none" stroke="{C_SLATE}" stroke-width="1.3" stroke-dasharray="4.5 3" marker-end="url(#arr-slate)"/>')

    # Integrated Model Hyperparameters Footer inside the same unified plate (eliminates competing left-bar style!)
    add(f'<line x1="40" y1="494" x2="248" y2="494" stroke="{C_RULE_L}" stroke-width="0.7"/>')
    add(f'<text x="40" y="515" font-family="{F_SANS}" font-size="10.8" font-weight="600" letter-spacing="0.6" fill="{C_MUTED}">BASE ARCHITECTURE</text>')
    add(f'<text x="40" y="540" font-family="{F_MATH}" font-size="13.8" fill="{C_BODY}"><tspan font-weight="700" fill="{C_INK}">N</tspan>=6 layers  ·  <tspan font-weight="700" fill="{C_INK}">h</tspan>=8 heads</text>')
    add(f'<text x="40" y="563" font-family="{F_MATH}" font-size="13.6" fill="{C_BODY}">d<tspan dy="2.5" font-size="8.8" font-style="italic">model</tspan><tspan dy="-2.5">=512  ·  d</tspan><tspan dy="2.5" font-size="8.8" font-style="italic">k</tspan><tspan dy="-2.5">=d</tspan><tspan dy="2.5" font-size="8.8" font-style="italic">v</tspan><tspan dy="-2.5">=64</tspan></text>')
    add(f'<text x="40" y="584" font-family="{F_MATH}" font-size="13.6" fill="{C_BODY}">d<tspan dy="2.5" font-size="8.8" font-style="italic">ff</tspan><tspan dy="-2.5">=2048  ·  dropout 0.1</tspan></text>')

    # ==========================================================================
    # LAYER 4: RIGHT COLUMN (LOUPE 2 + UNIFIED TABLE 1 & TABLE 2 PAYOFF PLATE)
    # Groups BOTH theoretical complexity & empirical WMT'14 BLEU in one zone!
    # ==========================================================================
    # --- LOUPE 2 (Top-Right, cx=1116, cy=172, r=114): MULTI-HEAD ATTENTION (h=8) ---
    l2x, l2y, l2r = 1116.0, 172.0, 114.0
    draw_precision_loupe(add, l2x, l2y, l2r, C_INK)
    add('<g clip-path="url(#clip-l2)">')
    # Placed at dy=-64 inside r_inner=109 -> >34 px radial bezel clearance!
    add(f'<text x="{l2x:.0f}" y="108" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.8" fill="{C_INK}" text-anchor="middle">MULTI-HEAD</text>')
    add(f'<line x1="1062" y1="115" x2="1170" y2="115" stroke="{C_RULE}" stroke-width="0.6"/>')

    # Sculpted 3D fanned array of h=8 parallel attention heads (Obsidian -> Slate gradient, NO misleading Carmine!)
    for hi in range(8):
        hx = 1044.0 + hi * 18.2
        col_h = C_INK if hi == 0 else C_SLATE
        op_h = 0.88 if hi == 0 else (0.30 + hi * 0.075)
        add(f'<polygon points="{hx:.1f},130 {hx+11.5:.1f},123 {hx+11.5:.1f},158 {hx:.1f},165" fill="{col_h}" fill-opacity="{op_h:.2f}" stroke="{C_INK}" stroke-width="0.55"/>')

    add('<rect x="1026" y="174" width="180" height="62" rx="1.5" fill="url(#chart-bg)" stroke="#D5DCE4" stroke-width="0.6"/>')
    add(
        f'<text x="{l2x:.0f}" y="198" font-family="{F_MATH}" font-size="13.8" fill="{C_INK}" text-anchor="middle">'
        f'Concat(h<tspan dy="2.5" font-size="8.8" font-style="italic">1..8</tspan><tspan dy="-2.5">)</tspan>'
        f'<tspan font-weight="700">W</tspan><tspan dy="-4.2" font-size="8.6">O</tspan></text>'
    )
    add(
        f'<text x="{l2x:.0f}" y="222" font-family="{F_MATH}" font-size="12.2" fill="{C_MUTED}" text-anchor="middle">'
        f'h<tspan dy="2" font-size="8.2" font-style="italic">i</tspan><tspan dy="-2">=Attn(QW</tspan>'
        f'<tspan dy="-3.6" font-size="7.6">Q</tspan><tspan dy="3.6">,KW</tspan>'
        f'<tspan dy="-3.6" font-size="7.6">K</tspan><tspan dy="3.6">,VW</tspan>'
        f'<tspan dy="-3.6" font-size="7.6">V</tspan><tspan dy="3.6">)</tspan></text>'
    )
    add('</g>')

    # --- BOTTOM-RIGHT UNIFIED PAYOFF PLATE: COMPLEXITY (Table 1) + BLEU (Table 2) ---
    # Exact mirror height & container idiom of Bottom-Left Plate (y=314..594, 16 px padding!)
    px0, py0, pw, ph = 948.0, 314.0, 288.0, 280.0
    draw_unified_plate(add, px0, py0, pw, ph, C_INK)

    # Upper Half: Theoretical Sequential Path Length (Table 1)
    add(f'<text x="{px0 + 16}" y="338" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">SEQUENTIAL PATH</text>')
    add(f'<text x="{px0 + pw - 16}" y="338" font-family="{F_SANS}" font-size="10.6" fill="{C_MUTED}" text-anchor="end">Table 1</text>')
    add(f'<line x1="{px0 + 16}" y1="347" x2="{px0 + pw - 16}" y2="347" stroke="{C_RULE_L}" stroke-width="0.7"/>')

    rows = [
        ("Self-Attention", "O(1)", "O(n²·d)", C_INK, True, 371),
        ("Convolutional", "O(log n)", "O(k·n·d²)", C_MUTED, False, 404),
        ("Recurrent", "O(n)", "O(n·d²)", C_ACC, False, 434),   # Carmine = O(n) sequential bottleneck!
    ]
    for name, path_str, ops_str, col, is_hero, ry in rows:
        if is_hero:
            add(f'<rect x="{px0 + 14}" y="{ry - 17}" width="{pw - 28:.0f}" height="27" rx="1.5" fill="url(#chart-bg)" stroke="#CFD6DF" stroke-width="0.6"/>')
            add(f'<rect x="{px0 + 14}" y="{ry - 17}" width="2.6" height="27" fill="{C_INK}"/>')
        add(f'<text x="{px0 + 24}" y="{ry}" font-family="{F_SANS}" font-size="11.2" font-weight="{"600" if is_hero or col==C_ACC else "500"}" fill="{col}">{name}</text>')
        add(f'<text x="{px0 + 142}" y="{ry}" font-family="{F_MATH}" font-size="11.2" fill="{C_MUTED}">{ops_str}</text>')
        add(f'<text x="{px0 + pw - 20}" y="{ry + 1}" font-family="{F_MATH}" font-size="14.0" font-weight="700" fill="{col}" text-anchor="end">{path_str}</text>')

    # Crisp divider separating Theoretical Path Length & Empirical Translation Payoff
    add(f'<line x1="{px0 + 16}" y1="454" x2="{px0 + pw - 16}" y2="454" stroke="{C_RULE}" stroke-width="0.75"/>')

    # Lower Half: Empirical WMT'14 EN-DE Benchmark (Table 2)
    add(f'<text x="{px0 + 16}" y="492" font-family="{F_SERIF}" font-size="29.0" font-weight="600" fill="{C_INK}">28.4</text>')
    add(f'<text x="{px0 + 88}" y="478" font-family="{F_SANS}" font-size="11.4" font-weight="600" fill="{C_INK}">BLEU (WMT&apos;14 EN–DE)</text>')
    add(f'<text x="{px0 + 88}" y="494" font-family="{F_SERIF}" font-size="11.4" font-style="italic" fill="{C_MUTED}">Table 2 · 10–50× lower FLOPs</text>')

    bars = [
        ("Transformer", 128, "28.4", C_INK, True, 524),
        ("ConvS2S Ens.", 100, "26.4", C_SLATE, False, 550),
        ("GNMT + RL", 76, "24.6", C_MUTED, False, 576),
    ]
    for blbl, bw, bval, bcol, bold, by in bars:
        add(f'<text x="{px0 + 16}" y="{by}" font-family="{F_SANS}" font-size="11.0" font-weight="{"600" if bold else "500"}" fill="{bcol}">{blbl}</text>')
        add(f'<rect x="{px0 + 108}" y="{by - 9}" width="{bw}" height="10.5" rx="1.5" fill="{bcol}" fill-opacity="{0.92 if bold else 0.38}"/>')
        add(f'<text x="{px0 + 115 + bw}" y="{by}" font-family="{F_SANS}" font-size="11.0" font-weight="{"600" if bold else "500"}" fill="{bcol}">{bval}</text>')

    add("</svg>")
    return "\n".join(parts)


def main() -> None:
    fetch_fonts(FONT_DIR)
    svg_path = HERE / "transformer_example.svg"
    svg_path.write_text(build_svg(build_font_css([FONT_DIR])), encoding="utf-8")
    res = render_svg(svg_path, width_in=7.16, dpi=300)
    preview_path = HERE / "preview.png"
    if res["png"]:
        Path(res["png"]).replace(preview_path)
    report = audit_svg(svg_path, target_width_in=7.16)
    print(f"Built {res['pdf']} ({res['pdf_bytes']:,} bytes) | Preview: {preview_path}")
    print(f"Readability audit: {report['status']} (min_primary_pt={report['min_primary_pt']} pt, warnings={report['warnings']})")


if __name__ == "__main__":
    main()
