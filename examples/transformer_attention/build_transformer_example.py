"""Aggressive Cross-Domain Stress Test: 3D Isometric Transformer Architecture
("Attention Is All You Need", Vaswani et al., NeurIPS 2017).

Proves the `scientific-3d-graphical-abstract` skill generalizes far beyond robotics
tabletops and underwater scenes to Deep Learning / NLP architecture figures using a
completely different twin-tower 3D layout, while preserving the exact publication craft:
  - Twin sculpted 3D isometric glass-and-titanium Encoder & Decoder stacks (N=6 layers)
    linked by an elevated 3D Cross-Attention (K, V) bridge
  - Iconic frosted Oxford-Carmine upper-triangular causal mask (-inf) on Decoder self-attention
  - Computed multi-frequency Sinusoidal Positional Encoding waveforms + Table 1 O(1) path length
  - Two vertically stacked precision optical zoom loupes: Scaled Dot-Product Attention (Eq. 1)
    and 3D fanned h=8 Multi-Head Attention
  - Vaswani Table 2 empirical payoff card (28.4 BLEU on WMT'14 EN-DE)
  - Embedded STIX Two Text/Math + IBM Plex Sans (`font-synthesis: none`), verified >= 4.3 pt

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
    """Return top, left-bevel, right-bevel, and shadow polygon strings for a 3D isometric slab."""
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
    # Top-left chamfer specular highlight
    add(f'<polyline points="{cx - rx + 1:.1f},{cy:.1f} {cx:.1f},{cy - ry + 0.8:.1f} {cx + rx - 1:.1f},{cy:.1f}" fill="none" stroke="#FFFFFF" stroke-width="0.8" stroke-opacity="0.78"/>')
    add("</g>")


def draw_mini_attn_matrix(add, cx: float, cy: float, rx: float, ry: float, masked: bool = False) -> None:
    """Draw a 5x5 isometric attention heatmap projected directly onto a 3D slab surface."""
    n = 5
    # Deterministic attention intensity matrix (self/causal patterns)
    weights = [
        [0.85, 0.25, 0.15, 0.10, 0.08],
        [0.35, 0.78, 0.30, 0.14, 0.10],
        [0.18, 0.42, 0.82, 0.28, 0.12],
        [0.12, 0.22, 0.48, 0.80, 0.32],
        [0.10, 0.15, 0.25, 0.44, 0.88],
    ]
    def mpt(u: float, v: float) -> tuple[float, float]:
        # Map (u, v) in [0,1]^2 onto diamond centered at (cx, cy)
        du = (u - 0.5)
        dv = (v - 0.5)
        x = cx + (du + dv) * rx
        y = cy + (du - dv) * ry
        return (x, y)

    for i in range(n):
        for j in range(n):
            u0, u1 = i / n, (i + 1) / n
            v0, v1 = j / n, (j + 1) / n
            p00, p10, p11, p01 = mpt(u0, v0), mpt(u1, v0), mpt(u1, v1), mpt(u0, v1)
            pts = f"{p00[0]:.1f},{p00[1]:.1f} {p10[0]:.1f},{p10[1]:.1f} {p11[0]:.1f},{p11[1]:.1f} {p01[0]:.1f},{p01[1]:.1f}"
            if masked and j > i:
                # Upper-triangular causal mask (-inf) in frosted Oxford Carmine!
                add(f'<polygon points="{pts}" fill="{PAL["accent"]}" fill-opacity="0.22" stroke="{PAL["accent"]}" stroke-width="0.45" stroke-opacity="0.65"/>')
            else:
                w = weights[i][j]
                add(f'<polygon points="{pts}" fill="{PAL["slate"]}" fill-opacity="{0.10 + 0.68 * w:.2f}" stroke="#FFFFFF" stroke-width="0.45" stroke-opacity="0.6"/>')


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
  <linearGradient id="slab-top-light" x1="10%" y1="0%" x2="90%" y2="100%">
    <stop offset="0%" stop-color="#FFFFFF"/><stop offset="55%" stop-color="#F2F5F9"/><stop offset="100%" stop-color="#E3E9F0"/>
  </linearGradient>
  <linearGradient id="slab-top-slate" x1="10%" y1="0%" x2="90%" y2="100%">
    <stop offset="0%" stop-color="#EDF3F8"/><stop offset="60%" stop-color="#DCE6F0"/><stop offset="100%" stop-color="#C9D7E5"/>
  </linearGradient>
  <linearGradient id="slab-top-dark" x1="10%" y1="0%" x2="90%" y2="100%">
    <stop offset="0%" stop-color="#3A4A5C"/><stop offset="100%" stop-color="#1E2733"/>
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
  <linearGradient id="cone-r" x1="0%" y1="50%" x2="100%" y2="50%">
    <stop offset="0%" stop-color="{C_SLATE}" stop-opacity="0.09"/><stop offset="100%" stop-color="{C_SLATE}" stop-opacity="0.01"/>
  </linearGradient>
  <pattern id="micro-dots" width="18" height="18" patternUnits="userSpaceOnUse">
    <circle cx="9" cy="9" r="0.65" fill="#B6C0CC" fill-opacity="0.36"/>
  </pattern>
  <mask id="fade-dots">
    <radialGradient id="dot-mask-g" cx="48%" cy="54%" r="44%">
      <stop offset="0%" stop-color="#FFFFFF"/><stop offset="72%" stop-color="#FFFFFF" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#000000"/>
    </radialGradient>
    <rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="url(#dot-mask-g)"/>
  </mask>
  <clipPath id="clip-l1"><circle cx="1094" cy="134" r="106.0"/></clipPath>
  <clipPath id="clip-l2"><circle cx="1094" cy="368" r="99.0"/></clipPath>
</defs>""")

    # ==========================================================================
    # LAYER 0: PURE GALLERY WHITE CANVAS + SUBTLE CENTRAL DOT FIELD
    # ==========================================================================
    add(f'<rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="#FFFFFF"/>')
    add(f'<rect x="0" y="0" width="{W_PX:.0f}" height="{H_PX:.0f}" fill="url(#micro-dots)" mask="url(#fade-dots)"/>')

    # ==========================================================================
    # LAYER 1: SINGLE-LINE MONOGRAPH MASTHEAD
    # ==========================================================================
    add(f'<rect x="24" y="14" width="2.8" height="22" fill="{C_INK}"/>')
    add(f'<rect x="28.8" y="14" width="1.2" height="22" fill="{C_ACC}"/>')
    add(f'<text x="39" y="32" font-family="{F_SERIF}" font-size="22.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">TRANSFORMER</text>')
    add(f'<text x="218" y="31" font-family="{F_SERIF}" font-size="12.6" font-style="italic" fill="{C_MUTED}">Attention Is All You Need  ·  Vaswani et al. (2017)</text>')

    # ==========================================================================
    # LAYER 2: LEFT ANALYTICAL SPINE — TABLE 1 PATH LENGTH & POSITIONAL ENCODING
    # ==========================================================================
    # Card 1 (Top-Left): Per-Layer Path Length Comparison (Vaswani Table 1)
    add('<rect x="24" y="64" width="218" height="174" rx="2.5" fill="#101826" fill-opacity="0.065" filter="url(#lift-md)"/>')
    add('<rect x="24" y="60" width="218" height="174" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<line x1="24" y1="60.9" x2="242" y2="60.9" stroke="{C_INK}" stroke-width="2.0"/>')
    add(f'<text x="36" y="81" font-family="{F_SANS}" font-size="11.2" font-weight="600" letter-spacing="0.7" fill="{C_INK}">MAX PATH LENGTH</text>')
    add(f'<text x="230" y="81" font-family="{F_SANS}" font-size="10.6" fill="{C_MUTED}" text-anchor="end">Table 1</text>')
    add(f'<line x1="36" y1="90" x2="230" y2="90" stroke="{C_RULE_L}" stroke-width="0.7"/>')

    # 3 crisp rows: Self-Attention O(1), Recurrent O(n), Convolutional O(log_k n)
    rows = [
        ("Self-Attention", "O(1)", "O(n²·d)", C_INK, True, 118),
        ("Recurrent", "O(n)", "O(n·d²)", C_ACC, False, 162),
        ("Convolutional", "O(log n)", "O(k·n·d²)", C_MUTED, False, 206),
    ]
    for name, path_str, ops_str, col, is_hero, ry in rows:
        if is_hero:
            add(f'<rect x="32" y="{ry - 20}" width="202" height="36" rx="2" fill="url(#chart-bg)" stroke="#CFD6DF" stroke-width="0.6"/>')
            add(f'<rect x="32" y="{ry - 20}" width="2.8" height="36" fill="{C_INK}"/>')
        add(f'<text x="42" y="{ry - 3}" font-family="{F_SANS}" font-size="11.4" font-weight="600" fill="{col}">{name}</text>')
        add(f'<text x="42" y="{ry + 11}" font-family="{F_MATH}" font-size="11.2" fill="{C_MUTED}">{ops_str}</text>')
        add(f'<text x="226" y="{ry + 5}" font-family="{F_MATH}" font-size="15.0" font-weight="700" fill="{col}" text-anchor="end">{path_str}</text>')

    # Card 2 (Mid-Left): Computed Sinusoidal Positional Encoding Spectrum
    add('<rect x="24" y="264" width="218" height="196" rx="2.5" fill="#101826" fill-opacity="0.065" filter="url(#lift-md)"/>')
    add('<rect x="24" y="260" width="218" height="196" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<text x="36" y="281" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.6" fill="{C_INK}">POSITIONAL ENCODING</text>')
    add(f'<line x1="36" y1="290" x2="230" y2="290" stroke="{C_RULE_L}" stroke-width="0.7"/>')

    # Computed multi-frequency sinusoids (4 geometric wavelengths across position axis!)
    add('<rect x="36" y="299" width="194" height="92" rx="1.5" fill="url(#chart-bg)" stroke="#D5DCE4" stroke-width="0.6"/>')
    freqs = [(0.16, C_INK, 1.7, 320), (0.09, C_SLATE, 1.45, 342), (0.045, "#5E7B94", 1.25, 362), (0.022, C_ACC, 1.25, 378)]
    for freq, col, sw, base_y in freqs:
        pts_w = []
        for step in range(49):
            wx = 40.0 + step * (186.0 / 48.0)
            wy = base_y + 9.5 * math.sin(step * freq * 3.14159)
            pts_w.append((wx, wy))
        add(f'<path d="{smooth_path(pts_w)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-opacity="0.88"/>')
    add(f'<text x="40" y="311" font-family="{F_SANS}" font-size="10.6" fill="{C_MUTED}">dim 2i</text>')
    add(f'<text x="226" y="387" font-family="{F_SANS}" font-size="10.6" fill="{C_MUTED}" text-anchor="end">pos →</text>')

    add(
        f'<text x="133" y="416" font-family="{F_MATH}" font-size="13.6" fill="{C_INK}" text-anchor="middle">'
        f'PE<tspan dy="2.5" font-size="8.8" font-style="italic">(pos,2i)</tspan><tspan dy="-2.5">=sin(pos/10</tspan>'
        f'<tspan dy="-4" font-size="8.6">4·2i/d</tspan><tspan dy="4">)</tspan></text>'
    )
    add(f'<text x="133" y="440" font-family="{F_SERIF}" font-size="11.6" font-style="italic" fill="{C_MUTED}" text-anchor="middle">d<tspan dy="2" font-size="8.4">model</tspan><tspan dy="-2"> = 512 · geometric wavelengths</tspan></text>')

    # Clean hairline connector from Positional Encoding -> directly into Encoder (+) node
    add(f'<path d="M 242,418 C 306,418 338,486 429,486" fill="none" stroke="{C_SLATE}" stroke-width="1.25" stroke-dasharray="4.5 3" marker-end="url(#arr-slate)"/>')

    # Bottom-Left Architecture Specs Strip (N=6, h=8, d_model=512, d_ff=2048)
    add(f'<line x1="26" y1="486" x2="26" y2="594" stroke="{C_INK}" stroke-width="1.8"/>')
    add(f'<text x="36" y="504" font-family="{F_SANS}" font-size="11.2" font-weight="600" letter-spacing="0.6" fill="{C_INK}">MODEL DIMENSIONS</text>')
    add(f'<text x="36" y="529" font-family="{F_MATH}" font-size="14.2" fill="{C_BODY}"><tspan font-weight="700" fill="{C_INK}">N</tspan>=6 layers  ·  <tspan font-weight="700" fill="{C_INK}">h</tspan>=8 heads</text>')
    add(f'<text x="36" y="556" font-family="{F_MATH}" font-size="14.2" fill="{C_BODY}">d<tspan dy="2.5" font-size="9.2" font-style="italic">model</tspan><tspan dy="-2.5">=512  ·  d</tspan><tspan dy="2.5" font-size="9.2" font-style="italic">k</tspan><tspan dy="-2.5">=d</tspan><tspan dy="2.5" font-size="9.2" font-style="italic">v</tspan><tspan dy="-2.5">=64</tspan></text>')
    add(f'<text x="36" y="583" font-family="{F_MATH}" font-size="14.2" fill="{C_BODY}">d<tspan dy="2.5" font-size="9.2" font-style="italic">ff</tspan><tspan dy="-2.5">=2048  ·  dropout 0.1</tspan></text>')

    # ==========================================================================
    # LAYER 3: HERO TWIN 3D ISOMETRIC ARCHITECTURE TOWERS (ENCODER + DECODER)
    # Encoder Tower center x = 442 | Decoder Tower center x = 768
    # ==========================================================================
    enc_x, dec_x = 442.0, 768.0

    # Ground tensor plinth shadow under BOTH towers
    add('<ellipse cx="442" cy="566" rx="132" ry="30" fill="#101826" fill-opacity="0.09" filter="url(#lift-lg)"/>')
    add('<ellipse cx="768" cy="566" rx="132" ry="30" fill="#101826" fill-opacity="0.09" filter="url(#lift-lg)"/>')

    # --- ENCODER TOWER (Left-Center, x=442) ---
    # Base Input Embedding Slab (y=536)
    draw_iso_slab(add, enc_x, 536, 108, 34, 11, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    # Subtle token columns engraved on base embedding slab
    for ti in range(-2, 3):
        tx = enc_x + ti * 24
        add(f'<rect x="{tx - 6:.1f}" y="527" width="12" height="16" rx="1.5" fill="{C_SLATE}" fill-opacity="{0.22 + (ti+2)*0.12:.2f}" stroke="{C_SLATE}" stroke-width="0.55"/>')
    add(f'<text x="{enc_x:.0f}" y="592" font-family="{F_SANS}" font-size="11.6" font-weight="600" letter-spacing="0.4" fill="{C_INK}" text-anchor="middle">INPUT EMBEDDING</text>')
    add(f'<text x="{enc_x:.0f}" y="608" font-family="{F_SERIF}" font-size="11.6" font-style="italic" fill="{C_MUTED}" text-anchor="middle">x<tspan dy="2" font-size="8.4">1</tspan><tspan dy="-2"> … x</tspan><tspan dy="2" font-size="8.4">n</tspan><tspan dy="-2">  (source tokens)</tspan></text>')

    # Positional Encoding (+) circle node above Input Embedding
    add(f'<line x1="{enc_x:.0f}" y1="520" x2="{enc_x:.0f}" y2="496" stroke="{C_INK}" stroke-width="1.4"/>')
    add(f'<circle cx="{enc_x:.0f}" cy="486" r="10.5" fill="#FFFFFF" stroke="{C_INK}" stroke-width="1.25"/>')
    add(f'<text x="{enc_x:.0f}" y="491" font-family="{F_MATH}" font-size="15.0" font-weight="700" fill="{C_INK}" text-anchor="middle">+</text>')
    add(f'<line x1="{enc_x:.0f}" y1="475" x2="{enc_x:.0f}" y2="444" stroke="{C_INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')

    # Architectural ghost stack outline (shows N=6 repeated Encoder layers!)
    add('<rect x="306" y="132" width="272" height="304" rx="4" fill="#F4F7FA" fill-opacity="0.48" stroke="#BDC7D4" stroke-width="0.85" stroke-dasharray="5 3.5"/>')
    add(f'<text x="318" y="152" font-family="{F_SANS}" font-size="11.4" font-weight="600" letter-spacing="0.7" fill="{C_INK}">ENCODER</text>')
    add(f'<text x="566" y="152" font-family="{F_MATH}" font-size="13.8" font-weight="700" fill="{C_SLATE}" text-anchor="end">N = 6×</text>')

    # Ghosted lower stack plates (layers 1..5 depth cue!)
    draw_iso_slab(add, enc_x, 416, 108, 30, 6, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)", shadow=False, opacity=0.45)
    draw_iso_slab(add, enc_x, 402, 108, 30, 6, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)", shadow=False, opacity=0.68)

    # Encoder Sub-layer 1: Multi-Head Self-Attention (y=368) with live 5x5 isometric attention matrix!
    draw_iso_slab(add, enc_x, 368, 114, 36, 12, "url(#slab-top-slate)", "url(#slab-slate-l)", "url(#slab-slate-r)")
    draw_mini_attn_matrix(add, enc_x, 368, 56, 19, masked=False)
    add(f'<text x="{enc_x:.0f}" y="325" font-family="{F_SANS}" font-size="11.4" font-weight="600" fill="{C_SLATE}" text-anchor="middle">Multi-Head Self-Attention</text>')

    # Encoder Add & Norm 1 (y=280) + sculpted 3D residual bypass arc on left flank!
    add(f'<path d="M 326,390 C 288,368 288,300 342,282" fill="none" stroke="{C_BODY}" stroke-width="1.35" marker-end="url(#arr-ink)"/>')
    add(f'<text x="292" y="340" font-family="{F_SANS}" font-size="10.6" font-weight="500" fill="{C_MUTED}" text-anchor="end">Res</text>')
    draw_iso_slab(add, enc_x, 278, 92, 22, 8, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{enc_x:.0f}" y="282" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_INK}" text-anchor="middle">Add &amp; Norm</text>')

    # Encoder Sub-layer 2: Position-Wise FFN (y=220)
    add(f'<line x1="{enc_x:.0f}" y1="256" x2="{enc_x:.0f}" y2="244" stroke="{C_INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>')
    draw_iso_slab(add, enc_x, 220, 108, 30, 11, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{enc_x:.0f}" y="218" font-family="{F_SANS}" font-size="11.4" font-weight="600" fill="{C_INK}" text-anchor="middle">Feed-Forward (FFN)</text>')
    add(f'<text x="{enc_x:.0f}" y="234" font-family="{F_MATH}" font-size="11.6" fill="{C_MUTED}" text-anchor="middle">ReLU(xW<tspan dy="2" font-size="8.0">1</tspan><tspan dy="-2">+b</tspan><tspan dy="2" font-size="8.0">1</tspan><tspan dy="-2">)W</tspan><tspan dy="2" font-size="8.0">2</tspan></text>')

    # Encoder Add & Norm 2 (top of Encoder stack, y=166) + residual arc
    add(f'<path d="M 332,248 C 292,232 292,182 346,168" fill="none" stroke="{C_BODY}" stroke-width="1.35" marker-end="url(#arr-ink)"/>')
    draw_iso_slab(add, enc_x, 166, 92, 22, 8, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{enc_x:.0f}" y="170" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_INK}" text-anchor="middle">Add &amp; Norm</text>')

    # --- DECODER TOWER (Right-Center, x=768) ---
    draw_iso_slab(add, dec_x, 536, 108, 34, 11, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    for ti in range(-2, 3):
        tx = dec_x + ti * 24
        col_t = C_ACC if ti == 2 else C_SLATE
        add(f'<rect x="{tx - 6:.1f}" y="527" width="12" height="16" rx="1.5" fill="{col_t}" fill-opacity="{0.22 + (ti+2)*0.12:.2f}" stroke="{col_t}" stroke-width="0.55"/>')
    add(f'<text x="{dec_x:.0f}" y="592" font-family="{F_SANS}" font-size="11.6" font-weight="600" letter-spacing="0.4" fill="{C_INK}" text-anchor="middle">OUTPUT EMBEDDING</text>')
    add(f'<text x="{dec_x:.0f}" y="608" font-family="{F_SERIF}" font-size="11.6" font-style="italic" fill="{C_MUTED}" text-anchor="middle">y<tspan dy="2" font-size="8.4">1</tspan><tspan dy="-2"> … y</tspan><tspan dy="2" font-size="8.4">t−1</tspan><tspan dy="-2">  (shifted right)</tspan></text>')

    add(f'<line x1="{dec_x:.0f}" y1="520" x2="{dec_x:.0f}" y2="496" stroke="{C_INK}" stroke-width="1.4"/>')
    add(f'<circle cx="{dec_x:.0f}" cy="486" r="10.5" fill="#FFFFFF" stroke="{C_INK}" stroke-width="1.25"/>')
    add(f'<text x="{dec_x:.0f}" y="491" font-family="{F_MATH}" font-size="15.0" font-weight="700" fill="{C_INK}" text-anchor="middle">+</text>')
    add(f'<line x1="{dec_x:.0f}" y1="475" x2="{dec_x:.0f}" y2="452" stroke="{C_INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')

    # Decoder N=6 Architectural Stack Frame
    add('<rect x="632" y="132" width="272" height="320" rx="4" fill="#F4F7FA" fill-opacity="0.48" stroke="#BDC7D4" stroke-width="0.85" stroke-dasharray="5 3.5"/>')
    add(f'<text x="644" y="152" font-family="{F_SANS}" font-size="11.4" font-weight="600" letter-spacing="0.7" fill="{C_INK}">DECODER</text>')
    add(f'<text x="892" y="152" font-family="{F_MATH}" font-size="13.8" font-weight="700" fill="{C_SLATE}" text-anchor="end">N = 6×</text>')

    # Ghosted lower stack echo slab
    draw_iso_slab(add, dec_x, 434, 108, 28, 6, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)", shadow=False, opacity=0.52)

    # Decoder Sub-layer 1: MASKED Multi-Head Self-Attention (y=404) with Oxford-Carmine Causal Mask (-inf)!
    draw_iso_slab(add, dec_x, 404, 114, 34, 12, "url(#slab-carm-top)", "#E6C7C9", "#CFA4A7", stroke=C_ACC)
    draw_mini_attn_matrix(add, dec_x, 404, 56, 18, masked=True)
    add(f'<text x="{dec_x:.0f}" y="365" font-family="{F_SANS}" font-size="11.4" font-weight="600" fill="{C_ACC}" text-anchor="middle">Masked Self-Attention (−∞)</text>')

    # Decoder Sub-layer 2: Cross-Attention (y=298) receiving K, V from Encoder + Q from Decoder!
    add(f'<line x1="{dec_x:.0f}" y1="352" x2="{dec_x:.0f}" y2="338" stroke="{C_INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>')
    draw_iso_slab(add, dec_x, 298, 114, 32, 11, "url(#slab-top-slate)", "url(#slab-slate-l)", "url(#slab-slate-r)")
    draw_mini_attn_matrix(add, dec_x, 298, 52, 16, masked=False)
    add(f'<text x="{dec_x:.0f}" y="261" font-family="{F_SANS}" font-size="11.4" font-weight="600" fill="{C_SLATE}" text-anchor="middle">Encoder–Decoder Cross-Attn</text>')

    # Decoder Sub-layer 3: Position-Wise FFN (y=218)
    add(f'<line x1="{dec_x:.0f}" y1="252" x2="{dec_x:.0f}" y2="242" stroke="{C_INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>')
    draw_iso_slab(add, dec_x, 218, 104, 28, 10, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{dec_x:.0f}" y="222" font-family="{F_SANS}" font-size="11.4" font-weight="600" fill="{C_INK}" text-anchor="middle">Feed-Forward + Norm</text>')

    # Decoder Top Add & Norm (y=166)
    draw_iso_slab(add, dec_x, 166, 90, 20, 8, "url(#slab-top-light)", "url(#slab-bevel-l)", "url(#slab-bevel-r)")
    add(f'<text x="{dec_x:.0f}" y="170" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_INK}" text-anchor="middle">Add &amp; Norm</text>')

    # --- ICONIC ELEVATED 3D CROSS-ATTENTION BRIDGE (Encoder Top -> Decoder Cross-Attn K, V!) ---
    add(
        f'<path d="M 442,144 L 442,112 C 442,100 452,96 468,96 L 584,96 C 600,96 608,104 608,120 '
        f'L 608,296 C 608,308 618,314 636,314 L 652,314" '
        f'fill="none" stroke="{C_INK}" stroke-width="2.4" stroke-linecap="round" marker-end="url(#arr-ink)"/>'
    )
    add(
        f'<path d="M 442,118 C 442,108 452,104 468,104 L 578,104 C 594,104 601,112 601,126 '
        f'L 601,290 C 601,300 612,306 636,306 L 652,306" '
        f'fill="none" stroke="{C_SLATE}" stroke-width="1.5" stroke-dasharray="4.5 2.5" marker-end="url(#arr-slate)"/>'
    )
    # Crisp K, V pill badge on the 3D Cross-Attention bridge!
    add('<rect x="572" y="192" width="62" height="24" rx="2.5" fill="#FFFFFF" stroke="#BFC8D4" stroke-width="0.75" filter="url(#lift-sm)"/>')
    add('<rect x="572" y="192" width="62" height="24" rx="2.5" fill="#FFFFFF" stroke="#BFC8D4" stroke-width="0.75"/>')
    add(f'<text x="603" y="209" font-family="{F_MATH}" font-size="14.5" font-weight="700" fill="{C_INK}" text-anchor="middle">K, V</text>')
    # Q badge rising cleanly beside the vertical arrow into Cross-Attention
    add('<rect x="778" y="335" width="22" height="18" rx="2" fill="#FFFFFF" stroke="#BFC8D4" stroke-width="0.65"/>')
    add(f'<text x="789" y="348" font-family="{F_MATH}" font-size="13.2" font-weight="700" fill="{C_SLATE}" text-anchor="middle">Q</text>')

    # --- TOP OUTPUT HEAD: LINEAR + SOFTMAX 3D PROBABILITY SPECTRUM (above Decoder!) ---
    add(f'<line x1="{dec_x:.0f}" y1="146" x2="{dec_x:.0f}" y2="112" stroke="{C_INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')
    add('<rect x="656" y="42" width="224" height="68" rx="2.5" fill="#101826" fill-opacity="0.065" filter="url(#lift-sm)"/>')
    add('<rect x="656" y="39" width="224" height="68" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<line x1="656" y1="39.9" x2="880" y2="39.9" stroke="{C_ACC}" stroke-width="1.8"/>')
    add(f'<text x="668" y="59" font-family="{F_SANS}" font-size="11.0" font-weight="600" letter-spacing="0.5" fill="{C_INK}">LINEAR + SOFTMAX</text>')
    add(
        f'<text x="668" y="84" font-family="{F_MATH}" font-size="13.8" fill="{C_BODY}">'
        f'P(y<tspan dy="2.5" font-size="9.0" font-style="italic">t</tspan><tspan dy="-2.5"> | y</tspan>'
        f'<tspan dy="2.5" font-size="9.0" font-style="italic">&lt;t</tspan><tspan dy="-2.5">, x)</tspan></text>'
    )
    # Miniature probability spectrum bars with highlighted argmax bar in Oxford Carmine!
    probs = [0.18, 0.10, 0.88, 0.24, 0.14, 0.08]
    for bi, pv in enumerate(probs):
        bx = 794 + bi * 12.5
        bh = pv * 38.0
        bcol = C_ACC if bi == 2 else C_SLATE
        add(f'<rect x="{bx:.1f}" y="{96 - bh:.1f}" width="8.5" height="{bh:.1f}" rx="1" fill="{bcol}" fill-opacity="{0.92 if bi == 2 else 0.35}"/>')
    add('<line x1="790" y1="96.5" x2="870" y2="96.5" stroke="#9AA5B4" stroke-width="0.7"/>')

    # ==========================================================================
    # LAYER 4: RIGHT OPTICAL ZOOM LOUPES + TABLE 2 BLEU PAYOFF CARD
    # ==========================================================================
    # Silky fading optical frustums from Decoder Masked/Cross Attention -> Right Loupes!
    add('<polygon points="882,302 998,74 998,194 882,314" fill="url(#cone-r)"/>')
    add('<polygon points="882,390 1004,310 1004,424 882,404" fill="url(#cone-r)"/>')

    # --- LOUPE 1 (Top-Right): SCALED DOT-PRODUCT ATTENTION (Vaswani Fig. 2 Left + Eq. 1) ---
    l1x, l1y, l1r = 1094.0, 134.0, 110.0
    draw_precision_loupe(add, l1x, l1y, l1r, C_SLATE)
    add('<g clip-path="url(#clip-l1)">')
    add(f'<text x="{l1x:.0f}" y="54" font-family="{F_SANS}" font-size="10.8" font-weight="600" letter-spacing="0.8" fill="{C_INK}" text-anchor="middle">DOT-PRODUCT ATTN</text>')
    add(f'<line x1="1028" y1="61" x2="1160" y2="61" stroke="{C_RULE}" stroke-width="0.6"/>')

    # Crisp horizontal step-flow chain inside Loupe 1 (centered in wider mid-chord!)
    steps = [
        (1027, "QK⊤", C_SLATE, "#EDF3F8"),
        (1072, "÷√dₖ", C_BODY, "#F4F6F9"),
        (1117, "Mask", C_ACC, "#FCF4F4"),
        (1162, "Soft·V", C_INK, "#EDF3F8"),
    ]
    for sx, slbl, scol, sbg in steps:
        add(f'<rect x="{sx - 20}" y="86" width="40" height="23" rx="2" fill="{sbg}" stroke="{scol}" stroke-width="0.75"/>')
        add(f'<text x="{sx}" y="101.5" font-family="{F_SANS}" font-size="10.5" font-weight="600" fill="{scol}" text-anchor="middle">{slbl}</text>')
    for ax in [1047, 1092, 1137]:
        add(f'<line x1="{ax}" y1="97.5" x2="{ax + 5}" y2="97.5" stroke="{C_BODY}" stroke-width="1.1"/>')

    # Exact Vaswani Eq. (1) in large razor-sharp STIX Two Text/Math!
    add('<rect x="994" y="124" width="200" height="84" fill="url(#chart-bg)" stroke="#D5DCE4" stroke-width="0.6"/>')
    add(
        f'<text x="{l1x:.0f}" y="153" font-family="{F_MATH}" font-size="14.2" fill="{C_INK}" text-anchor="middle">'
        f'softmax<tspan>(</tspan><tspan font-weight="700">Q</tspan><tspan font-weight="700">K</tspan>'
        f'<tspan dy="-4.5" font-size="8.8">⊤</tspan><tspan dy="4.5"> / √d</tspan>'
        f'<tspan dy="2.5" font-size="9.0" font-style="italic">k</tspan><tspan dy="-2.5">) </tspan>'
        f'<tspan font-weight="700">V</tspan></text>'
    )
    add(f'<text x="{l1x:.0f}" y="182" font-family="{F_SERIF}" font-size="11.6" font-style="italic" fill="{C_MUTED}" text-anchor="middle">1/√d<tspan dy="2" font-size="8.4">k</tspan><tspan dy="-2"> prevents softmax saturation</tspan></text>')
    add('</g>')

    # --- LOUPE 2 (Mid-Right): MULTI-HEAD ATTENTION (h=8 3D Fanned Parallel Heads!) ---
    l2x, l2y, l2r = 1094.0, 368.0, 104.0
    draw_precision_loupe(add, l2x, l2y, l2r, C_INK)
    add('<g clip-path="url(#clip-l2)">')
    add(f'<text x="{l2x:.0f}" y="294" font-family="{F_SANS}" font-size="10.8" font-weight="600" letter-spacing="0.8" fill="{C_INK}" text-anchor="middle">MULTI-HEAD (h = 8)</text>')
    add(f'<line x1="1032" y1="301" x2="1156" y2="301" stroke="{C_RULE}" stroke-width="0.6"/>')

    # Sculpted 3D isometric fanned array of 8 parallel attention head wafers!
    for hi in range(8):
        hx = 1022.0 + hi * 17.5
        col_h = C_ACC if hi == 7 else (C_INK if hi == 0 else C_SLATE)
        op_h = 0.88 if hi in (0, 7) else (0.28 + hi * 0.08)
        add(f'<polygon points="{hx:.1f},317 {hx+11:.1f},310 {hx+11:.1f},349 {hx:.1f},356" fill="{col_h}" fill-opacity="{op_h:.2f}" stroke="{C_INK}" stroke-width="0.55"/>')
    add(f'<text x="{l2x:.0f}" y="371" font-family="{F_SANS}" font-size="10.8" font-weight="600" fill="{C_SLATE}" text-anchor="middle">Concat(head₁…head₈) → Linear</text>')

    add('<rect x="1000" y="381" width="188" height="74" fill="url(#chart-bg)" stroke="#D5DCE4" stroke-width="0.6"/>')
    add(
        f'<text x="{l2x:.0f}" y="405" font-family="{F_MATH}" font-size="13.8" fill="{C_INK}" text-anchor="middle">'
        f'MHA = Concat(h<tspan dy="2.5" font-size="8.8" font-style="italic">1..8</tspan><tspan dy="-2.5">)</tspan>'
        f'<tspan font-weight="700">W</tspan><tspan dy="-4.2" font-size="8.6">O</tspan></text>'
    )
    add(
        f'<text x="{l2x:.0f}" y="427" font-family="{F_MATH}" font-size="12.2" fill="{C_MUTED}" text-anchor="middle">'
        f'h<tspan dy="2" font-size="8.2" font-style="italic">i</tspan><tspan dy="-2">=Attn(QW</tspan>'
        f'<tspan dy="-3.6" font-size="7.6">Q</tspan><tspan dy="3.6">, KW</tspan>'
        f'<tspan dy="-3.6" font-size="7.6">K</tspan><tspan dy="3.6">, VW</tspan>'
        f'<tspan dy="-3.6" font-size="7.6">V</tspan><tspan dy="3.6">)</tspan></text>'
    )
    add('</g>')

    # --- BOTTOM-RIGHT: VASWANI TABLE 2 EMPIRICAL PAYOFF CARD (WMT'14 EN-DE) ---
    px0, py0, pw, ph = 948.0, 490.0, 288.0, 114.0
    add(f'<rect x="{px0:.1f}" y="{py0 + 4:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="2.5" fill="#101826" fill-opacity="0.08" filter="url(#lift-md)"/>')
    add(f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="2.0" fill="#FFFFFF" stroke="#C5CDD7" stroke-width="0.75"/>')
    add(f'<line x1="{px0:.1f}" y1="{py0 + 0.9:.1f}" x2="{px0 + pw:.1f}" y2="{py0 + 0.9:.1f}" stroke="{C_INK}" stroke-width="2.0"/>')
    add(f'<text x="{px0 + 14}" y="{py0 + 38}" font-family="{F_SERIF}" font-size="30.0" font-weight="600" fill="{C_INK}">28.4</text>')
    add(f'<text x="{px0 + 84}" y="{py0 + 25}" font-family="{F_SANS}" font-size="12.0" font-weight="600" fill="{C_INK}">BLEU (WMT&apos;14 EN–DE)</text>')
    add(f'<text x="{px0 + 84}" y="{py0 + 40}" font-family="{F_SERIF}" font-size="11.4" font-style="italic" fill="{C_MUTED}">Table 2 · 10–50× lower FLOPs</text>')

    # Clean compact horizontal comparison bars (Transformer big vs ConvS2S vs GNMT+RL)
    bars = [
        ("Transformer (big)", 132, "28.4", C_INK, True, py0 + 62),
        ("ConvS2S Ens.", 104, "26.4", C_SLATE, False, py0 + 82),
        ("GNMT+RL", 78, "24.6", C_MUTED, False, py0 + 102),
    ]
    for blbl, bw, bval, bcol, bold, by in bars:
        add(f'<text x="{px0 + 14}" y="{by}" font-family="{F_SANS}" font-size="10.8" font-weight="{"600" if bold else "500"}" fill="{bcol}">{blbl}</text>')
        add(f'<rect x="{px0 + 116}" y="{by - 9}" width="{bw}" height="10" rx="1.5" fill="{bcol}" fill-opacity="{0.92 if bold else 0.42}"/>')
        add(f'<text x="{px0 + 122 + bw}" y="{by}" font-family="{F_SANS}" font-size="10.8" font-weight="{"600" if bold else "500"}" fill="{bcol}">{bval}</text>')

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
