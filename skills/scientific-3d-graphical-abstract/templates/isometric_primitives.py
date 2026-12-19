"""Reusable 3D Isometric & Industrial-Illustration SVG Primitives (Zero Dependencies).

Provides the exact geometric projection, metallic/glass shaders, precision-bezel zoom loupes,
gallery photo matting, and OTF font-embedding utilities used to produce Nature / IEEE /
Science Robotics graphical abstracts in pure Python + SVG.
"""

from __future__ import annotations

import base64
import math
from pathlib import Path

# Clean near-monochrome architectural palette (no AI brand hues)
PALETTE_MONOCHROME = {
    "white": "#FFFFFF",
    "paper": "#FAFBFD",
    "plat": "#F3F5F8",
    "rule": "#CFD6DF",
    "rule_light": "#E3E8EE",
    "ink": "#15181D",
    "body": "#323842",
    "muted": "#6B7482",
    "soft": "#96A0AD",
    "slate": "#2B4861",
    "accent": "#9F252B",  # Surgical Oxford Carmine
}

# Underwater / marine robotics variant (pure white outer margin + subtle abyssal water tint)
PALETTE_UNDERWATER = {
    "white": "#FFFFFF",
    "paper": "#FAFBFD",
    "plat": "#EFF4F8",
    "water_top": "#DCEBF4",
    "water_deep": "#B8D2E3",
    "seabed_light": "#E7E4DC",
    "seabed_dark": "#CFC9BC",
    "rule": "#C8D3DE",
    "rule_light": "#E1E8F0",
    "ink": "#141A21",
    "body": "#2F3B47",
    "muted": "#647280",
    "soft": "#91A0AE",
    "slate": "#1E4B6E",   # Abyssal steel-navy
    "accent": "#B23A2C",  # Surgical hazard / active-control vermilion
}

F_SERIF = "'STIX Two Text', Georgia, serif"
F_SANS = "'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif"
F_MATH = "'STIX Two Text', 'STIX Two Math', serif"


def b64_file(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_font_css(font_dirs: list[Path]) -> str:
    """Embed STIX Two Text, STIX Two Math, and IBM Plex Sans OTFs with font-synthesis: none."""
    spec = [
        ("IBM Plex Sans", "400", "normal", "IBMPlexSans-Regular.otf"),
        ("IBM Plex Sans", "500", "normal", "IBMPlexSans-Medium.otf"),
        ("IBM Plex Sans", "600", "normal", "IBMPlexSans-SemiBold.otf"),
        ("IBM Plex Sans", "700", "normal", "IBMPlexSans-Bold.otf"),
        ("IBM Plex Sans", "400", "italic", "IBMPlexSans-Italic.otf"),
        ("STIX Two Text", "400", "normal", "STIXTwoText-Regular.otf"),
        ("STIX Two Text", "500", "normal", "STIXTwoText-Medium.otf"),
        ("STIX Two Text", "600", "normal", "STIXTwoText-SemiBold.otf"),
        ("STIX Two Text", "700", "normal", "STIXTwoText-Bold.otf"),
        ("STIX Two Text", "400", "italic", "STIXTwoText-Italic.otf"),
        ("STIX Two Text", "700", "italic", "STIXTwoText-BoldItalic.otf"),
        ("STIX Two Math", "400", "normal", "STIXTwoMath-Regular.otf"),
    ]
    blocks = ["text, tspan { font-synthesis: none; text-rendering: geometricPrecision; }"]
    for fam, wt, st, fname in spec:
        for d in font_dirs:
            p = d / fname
            if p.exists():
                uri = b64_file(p, "font/otf")
                blocks.append(
                    f"@font-face {{ font-family: '{fam}'; font-weight: {wt}; font-style: {st}; "
                    f"src: url('{uri}') format('opentype'); }}"
                )
                break
    return "\n".join(blocks)


class IsometricBox:
    """Parametric 3D isometric projector mapping normalized (u, v, z) -> screen (x, y).

    Corners at z=0:
        L = (u=0, v=0)  front-left
        B = (u=1, v=0)  front-bottom
        T = (u=0, v=1)  back-top
        R = (u=1, v=1)  back-right
    Positive z lifts vertically upward (-y in SVG pixels).
    """

    def __init__(
        self,
        L: tuple[float, float] = (240.0, 386.0),
        T: tuple[float, float] = (556.0, 252.0),
        R: tuple[float, float] = (878.0, 322.0),
        B: tuple[float, float] = (584.0, 468.0),
        z_scale: float = 120.0,
    ) -> None:
        self.L, self.T, self.R, self.B = L, T, R, B
        self.z_scale = z_scale

    def pt(self, u: float, v: float, z: float = 0.0) -> tuple[float, float]:
        x = (
            (1 - u) * (1 - v) * self.L[0]
            + u * (1 - v) * self.B[0]
            + (1 - u) * v * self.T[0]
            + u * v * self.R[0]
        )
        y = (
            (1 - u) * (1 - v) * self.L[1]
            + u * (1 - v) * self.B[1]
            + (1 - u) * v * self.T[1]
            + u * v * self.R[1]
            - z * self.z_scale
        )
        return (x, y)


def smooth_path(pts: list[tuple[float, float]]) -> str:
    """Catmull-Rom spline converted to crisp cubic Bezier SVG path."""
    if len(pts) < 2:
        return ""
    d = [f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"]
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d.append(f"C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d)


def core_defs_svg(accent: str = "#9F252B", slate: str = "#2B4861") -> str:
    """Standard high-craft gradients, soft elevation shadows, patterns, and arrowheads."""
    return f"""
  <linearGradient id="table-surf" x1="12%" y1="0%" x2="88%" y2="100%">
    <stop offset="0%" stop-color="#FAFBFD"/>
    <stop offset="48%" stop-color="#F1F4F8"/>
    <stop offset="100%" stop-color="#E6EBF1"/>
  </linearGradient>
  <linearGradient id="seabed-surf" x1="10%" y1="0%" x2="90%" y2="100%">
    <stop offset="0%" stop-color="#F3F1EB"/>
    <stop offset="55%" stop-color="#E6E2D8"/>
    <stop offset="100%" stop-color="#D7D1C4"/>
  </linearGradient>
  <linearGradient id="water-top-grad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#E5F1F8" stop-opacity="0.34"/>
    <stop offset="55%" stop-color="#C8E0EE" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#9FC5DC" stop-opacity="0.28"/>
  </linearGradient>
  <linearGradient id="water-front-grad" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#B9D7E8" stop-opacity="0.20"/>
    <stop offset="100%" stop-color="#1E4B6E" stop-opacity="0.10"/>
  </linearGradient>
  <linearGradient id="sonar-cone" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="{slate}" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="{slate}" stop-opacity="0.03"/>
  </linearGradient>
  <linearGradient id="metal-cyl" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#222832"/>
    <stop offset="22%" stop-color="#596474"/>
    <stop offset="38%" stop-color="#7A8697"/>
    <stop offset="68%" stop-color="#2F3744"/>
    <stop offset="100%" stop-color="#191E26"/>
  </linearGradient>
  <linearGradient id="metal-cap" x1="15%" y1="0%" x2="85%" y2="100%">
    <stop offset="0%" stop-color="#8B96A6"/>
    <stop offset="50%" stop-color="#697485"/>
    <stop offset="100%" stop-color="#4A5362"/>
  </linearGradient>
  <linearGradient id="bezel-metal" x1="15%" y1="5%" x2="85%" y2="95%">
    <stop offset="0%" stop-color="#F4F6F9"/>
    <stop offset="32%" stop-color="#CFD6DF"/>
    <stop offset="65%" stop-color="#E8ECF1"/>
    <stop offset="100%" stop-color="#A8B2BF"/>
  </linearGradient>
  <radialGradient id="lens-opt" cx="42%" cy="34%" r="66%">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="82%" stop-color="#FCFDFE"/>
    <stop offset="100%" stop-color="#EFF3F7"/>
  </radialGradient>
  <linearGradient id="glass-accent" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0.28"/>
    <stop offset="16%" stop-color="{accent}" stop-opacity="0.15"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0.05"/>
  </linearGradient>
  <linearGradient id="chart-bg" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#F9FAFC"/>
    <stop offset="100%" stop-color="#F0F3F7"/>
  </linearGradient>
  <pattern id="accent-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(42)">
    <rect width="6" height="6" fill="{accent}" fill-opacity="0.038"/>
    <line x1="0" y1="0" x2="0" y2="6" stroke="{accent}" stroke-width="0.75" stroke-opacity="0.34"/>
  </pattern>
  <filter id="lift-lg" x="-20%" y="-20%" width="140%" height="145%"><feGaussianBlur stdDeviation="6.5"/></filter>
  <filter id="lift-md" x="-18%" y="-18%" width="136%" height="142%"><feGaussianBlur stdDeviation="4.0"/></filter>
  <filter id="lift-sm" x="-15%" y="-15%" width="130%" height="135%"><feGaussianBlur stdDeviation="2.2"/></filter>
  <filter id="ao-soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.6"/></filter>
  <filter id="ao-tight" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="0.9"/></filter>
  <marker id="arr-ink" markerUnits="userSpaceOnUse" markerWidth="7.5" markerHeight="6.4" refX="6.7" refY="3.2" orient="auto">
    <polygon points="0,0.6 7.0,3.2 0,5.8 1.5,3.2" fill="#15181D"/>
  </marker>
  <marker id="arr-slate" markerUnits="userSpaceOnUse" markerWidth="7.5" markerHeight="6.4" refX="6.7" refY="3.2" orient="auto">
    <polygon points="0,0.6 7.0,3.2 0,5.8 1.5,3.2" fill="{slate}"/>
  </marker>
  <marker id="arr-accent" markerUnits="userSpaceOnUse" markerWidth="8.2" markerHeight="6.8" refX="7.4" refY="3.4" orient="auto">
    <polygon points="0,0.6 7.6,3.4 0,6.2 1.6,3.4" fill="{accent}"/>
  </marker>
"""


def draw_machined_cylinder(add, cx: float, cy: float, rx: float, ry: float, h: float) -> None:
    add(f'<ellipse cx="{cx + 8.5:.1f}" cy="{cy + 3.2:.1f}" rx="{rx * 1.48:.1f}" ry="{ry * 1.32:.1f}" fill="#121822" fill-opacity="0.16" filter="url(#ao-soft)"/>')
    add(f'<ellipse cx="{cx:.1f}" cy="{cy + 0.8:.1f}" rx="{rx * 1.12:.1f}" ry="{ry * 1.14:.1f}" fill="#0D1219" fill-opacity="0.22" filter="url(#ao-tight)"/>')
    add(f'<path d="M {cx - rx:.1f},{cy - h:.1f} L {cx - rx:.1f},{cy:.1f} A {rx:.1f},{ry:.1f} 0 0,0 {cx + rx:.1f},{cy:.1f} L {cx + rx:.1f},{cy - h:.1f} Z" fill="url(#metal-cyl)" stroke="#1C222B" stroke-width="0.6"/>')
    add(f'<ellipse cx="{cx:.1f}" cy="{cy - h:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#metal-cap)" stroke="#232A35" stroke-width="0.65"/>')
    add(f'<ellipse cx="{cx:.1f}" cy="{cy - h:.1f}" rx="{rx * 0.72:.1f}" ry="{ry * 0.72:.1f}" fill="none" stroke="#FFFFFF" stroke-width="0.55" stroke-opacity="0.45"/>')


def draw_precision_loupe(add, cx: float, cy: float, r: float, accent: str = "#2B4861") -> None:
    add(f'<circle cx="{cx:.1f}" cy="{cy + 4.5:.1f}" r="{r:.1f}" fill="#111926" fill-opacity="0.085" filter="url(#lift-lg)"/>')
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#bezel-metal)" stroke="#7F8A98" stroke-width="0.7"/>')
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r - 4.6:.1f}" fill="url(#lens-opt)" stroke="{accent}" stroke-width="0.85" stroke-opacity="0.82"/>')
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r - 5.6:.1f}" fill="none" stroke="#FFFFFF" stroke-width="0.6" stroke-opacity="0.85"/>')
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        is_card, is_maj = (deg % 90 == 0), (deg % 30 == 0)
        r0 = r - 4.3
        r1 = r - 0.5 if is_card else (r - 1.3 if is_maj else r - 2.4)
        sw = "0.85" if is_card else ("0.55" if is_maj else "0.35")
        op = "0.75" if is_card else ("0.45" if is_maj else "0.28")
        add(f'<line x1="{cx + r0 * math.cos(rad):.1f}" y1="{cy + r0 * math.sin(rad):.1f}" x2="{cx + r1 * math.cos(rad):.1f}" y2="{cy + r1 * math.sin(rad):.1f}" stroke="#2B3340" stroke-width="{sw}" stroke-opacity="{op}"/>')


def draw_water_column_box(add, box: IsometricBox, z_surface: float = 0.85) -> None:
    """Draw a 3D isometric underwater volume (seabed plinth + translucent water column + surface ripples)."""
    L0, T0, R0, B0 = box.pt(0, 0, 0), box.pt(0, 1, 0), box.pt(1, 1, 0), box.pt(1, 0, 0)
    L1, T1, R1, B1 = box.pt(0, 0, z_surface), box.pt(0, 1, z_surface), box.pt(1, 1, z_surface), box.pt(1, 0, z_surface)

    # Soft studio shadow under seabed plinth
    add(f'<polygon points="{L0[0]+6:.1f},{L0[1]+18:.1f} {T0[0]+4:.1f},{T0[1]+16:.1f} {R0[0]+8:.1f},{R0[1]+18:.1f} {B0[0]+6:.1f},{B0[1]+22:.1f}" fill="#101826" fill-opacity="0.10" filter="url(#lift-lg)"/>')
    # Seabed plinth bevel thickness (14 px)
    add(f'<polygon points="{L0[0]:.1f},{L0[1]:.1f} {B0[0]:.1f},{B0[1]:.1f} {B0[0]:.1f},{B0[1]+14:.1f} {L0[0]:.1f},{L0[1]+14:.1f}" fill="#CFC8BA" stroke="#8C867A" stroke-width="0.65"/>')
    add(f'<polygon points="{B0[0]:.1f},{B0[1]:.1f} {R0[0]:.1f},{R0[1]:.1f} {R0[0]:.1f},{R0[1]+14:.1f} {B0[0]:.1f},{B0[1]+14:.1f}" fill="#B4ACA0" stroke="#787266" stroke-width="0.65"/>')
    # Seabed floor plane
    add(f'<polygon points="{L0[0]:.1f},{L0[1]:.1f} {T0[0]:.1f},{T0[1]:.1f} {R0[0]:.1f},{R0[1]:.1f} {B0[0]:.1f},{B0[1]:.1f}" fill="url(#seabed-surf)" stroke="#9B9588" stroke-width="0.75"/>')

    # Bathymetric grid + contour isolines on seabed
    for k in range(1, 7):
        t = k / 7.0
        a1, a2 = box.pt(t, 0, 0), box.pt(t, 1, 0)
        b1, b2 = box.pt(0, t, 0), box.pt(1, t, 0)
        add(f'<line x1="{a1[0]:.1f}" y1="{a1[1]:.1f}" x2="{a2[0]:.1f}" y2="{a2[1]:.1f}" stroke="#B8B1A3" stroke-width="0.45" stroke-opacity="0.65"/>')
        add(f'<line x1="{b1[0]:.1f}" y1="{b1[1]:.1f}" x2="{b2[0]:.1f}" y2="{b2[1]:.1f}" stroke="#B8B1A3" stroke-width="0.45" stroke-opacity="0.65"/>')

    # Back water-column vertical glass edges (subtle)
    add(f'<line x1="{T0[0]:.1f}" y1="{T0[1]:.1f}" x2="{T1[0]:.1f}" y2="{T1[1]:.1f}" stroke="#7CA2BC" stroke-width="0.6" stroke-dasharray="3 2.5" stroke-opacity="0.7"/>')
    # Translucent front glass faces of the 3D water column
    add(f'<polygon points="{L0[0]:.1f},{L0[1]:.1f} {B0[0]:.1f},{B0[1]:.1f} {B1[0]:.1f},{B1[1]:.1f} {L1[0]:.1f},{L1[1]:.1f}" fill="url(#water-front-grad)" stroke="#7EA4BE" stroke-width="0.55" stroke-opacity="0.6"/>')
    add(f'<polygon points="{B0[0]:.1f},{B0[1]:.1f} {R0[0]:.1f},{R0[1]:.1f} {R1[0]:.1f},{R1[1]:.1f} {B1[0]:.1f},{B1[1]:.1f}" fill="url(#water-front-grad)" stroke="#6C92AC" stroke-width="0.55" stroke-opacity="0.6"/>')
    # Translucent water surface top plane + specular front rim
    add(f'<polygon points="{L1[0]:.1f},{L1[1]:.1f} {T1[0]:.1f},{T1[1]:.1f} {R1[0]:.1f},{R1[1]:.1f} {B1[0]:.1f},{B1[1]:.1f}" fill="url(#water-top-grad)" stroke="#5E8BA8" stroke-width="0.75" stroke-opacity="0.75"/>')
    add(f'<polyline points="{L1[0]:.1f},{L1[1]:.1f} {B1[0]:.1f},{B1[1]:.1f} {R1[0]:.1f},{R1[1]:.1f}" fill="none" stroke="#FFFFFF" stroke-width="0.9" stroke-opacity="0.72"/>')

    # Engraved depth scale ticks along front-left vertical corner (L1 -> L0)
    for k in range(5):
        zf = z_surface * (1.0 - k / 4.0)
        p = box.pt(0, 0, zf)
        add(f'<line x1="{p[0]-4.5:.1f}" y1="{p[1]:.1f}" x2="{p[0]:.1f}" y2="{p[1]:.1f}" stroke="#4E6D82" stroke-width="0.65"/>')
