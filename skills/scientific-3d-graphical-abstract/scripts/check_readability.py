"""Audit an SVG figure's printed font readability & geometric layout hygiene (v2).

Checks:
  1. Printed point size (pt) of primary <text> labels vs. target journal width (default 7.16 in).
  2. Presence of `font-synthesis: none` (prevents browser faux-bold smearing on math fonts).
  3. Presence of embedded STIX Two Text OTF fonts.
  4. Raw literal underscores `_` in visible math text nodes.
  5. [v2] Circular zoom-loupe chord clearance: parses circular <clipPath> definitions and checks
     every <text> element inside clipped loupe groups to flag titles/equations crowding the
     curved bezel rim (< 10 px radial clearance).

Zero third-party dependencies (Python 3.9+ stdlib only).

Usage:
    python check_readability.py path/to/figure.svg --width-in 7.16
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_svg_to_pdf import parse_svg_dimensions


def _audit_circle_loupes(svg_text: str, min_clearance_px: float = 10.0) -> list[dict[str, object]]:
    """Detect <text> nodes inside circular <clipPath> groups that crowd the curved rim."""
    clips: dict[str, tuple[float, float, float]] = {}
    for m in re.finditer(
        r'<clipPath\b[^>]*\bid="([^"]+)"[^>]*>\s*<circle\b([^>]*)/?>',
        svg_text,
        flags=re.S,
    ):
        cid, attrs = m.group(1), m.group(2)
        cx_m = re.search(r'\bcx="([-0-9.]+)"', attrs)
        cy_m = re.search(r'\bcy="([-0-9.]+)"', attrs)
        r_m = re.search(r'\br="([-0-9.]+)"', attrs)
        if cx_m and cy_m and r_m:
            clips[cid] = (float(cx_m.group(1)), float(cy_m.group(1)), float(r_m.group(1)))

    crowded: list[dict[str, object]] = []
    for gm in re.finditer(r'<g\b[^>]*clip-path="url\(#([^)]+)\)"[^>]*>(.*?)</g>', svg_text, flags=re.S):
        cid, gbody = gm.group(1), gm.group(2)
        if cid not in clips:
            continue
        cx, cy, r = clips[cid]
        for tm in re.finditer(r"<text\b([^>]*)>(.*?)</text>", gbody, flags=re.S):
            tattrs, inner = tm.group(1), tm.group(2)
            xm = re.search(r'\bx="([-0-9.]+)"', tattrs)
            ym = re.search(r'\by="([-0-9.]+)"', tattrs)
            fsm = re.search(r'\bfont-size="([0-9.]+)"', tattrs)
            if not (xm and ym and fsm):
                continue
            tx, ty, fs = float(xm.group(1)), float(ym.group(1)), float(fsm.group(1))
            anc_m = re.search(r'\btext-anchor="([^"]+)"', tattrs)
            anchor = anc_m.group(1) if anc_m else "start"
            ls_m = re.search(r'\bletter-spacing="([-0-9.]+)"', tattrs)
            ls = float(ls_m.group(1)) if ls_m else 0.0

            plain = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
            if not plain:
                continue
            # Tspan-aware glyph advance estimate (accounts for smaller sub/superscript tspans)
            tokens = re.split(r"(<tspan\b[^>]*>.*?</tspan>)", inner, flags=re.S)
            est_w = 0.0
            for tok in tokens:
                if not tok:
                    continue
                sub_fs_m = re.search(r'\bfont-size="([0-9.]+)"', tok) if tok.startswith("<tspan") else None
                seg_fs = float(sub_fs_m.group(1)) if sub_fs_m else fs
                seg_txt = html.unescape(re.sub(r"<[^>]+>", "", tok))
                est_w += len(seg_txt) * (seg_fs * 0.53 + ls)
            if anchor == "middle":
                x0, x1 = tx - est_w / 2.0, tx + est_w / 2.0
            elif anchor == "end":
                x0, x1 = tx - est_w, tx
            else:
                x0, x1 = tx, tx + est_w
            y_top = ty - fs * 0.78
            y_bot = ty + fs * 0.22

            max_dist = max(
                math.hypot(x0 - cx, y_top - cy),
                math.hypot(x1 - cx, y_top - cy),
                math.hypot(x0 - cx, y_bot - cy),
                math.hypot(x1 - cx, y_bot - cy),
            )
            clearance = round(r - max_dist, 1)
            if clearance < min_clearance_px:
                crowded.append(
                    {
                        "clip_id": cid,
                        "text": plain[:48],
                        "clearance_px": clearance,
                    }
                )
    return crowded


def audit_svg(svg_path: Path, target_width_in: float = 7.16) -> dict[str, object]:
    text = svg_path.read_text(encoding="utf-8")
    w_px, h_px = parse_svg_dimensions(text)
    pt_per_px = (target_width_in * 72.0) / w_px

    all_px = [float(m.group(1)) for m in re.finditer(r'font-size\s*=\s*"([0-9.]+)"', text)]
    primary_px = [float(m.group(1)) for m in re.finditer(r'<text\b[^>]*font-size\s*=\s*"([0-9.]+)"', text)]

    all_pt = [round(s * pt_per_px, 2) for s in all_px]
    primary_pt = [round(s * pt_per_px, 2) for s in primary_px]

    has_font_synthesis_none = "font-synthesis: none" in text
    has_stix_text = "STIX Two Text" in text

    body = re.sub(r"<(style|defs)\b[^>]*>.*?</\1>", "", text, flags=re.S)
    raw_underscores: list[str] = []
    for node in re.findall(r"<text\b[^>]*>(.*?)</text>", body, flags=re.S):
        plain = re.sub(r"<[^>]+>", "", node).strip()
        if "_" in plain:
            raw_underscores.append(plain[:80])

    loupe_crowding = _audit_circle_loupes(text, min_clearance_px=10.0)

    warnings: list[str] = []
    if primary_pt and min(primary_pt) < 4.3:
        warnings.append(
            f"Smallest primary <text> label is {min(primary_pt):.2f} pt (< 4.3 pt IEEE floor). "
            "Use font-size >= 10.5 px at 1260 viewBox."
        )
    if not has_font_synthesis_none:
        warnings.append("Missing 'font-synthesis: none;' in <style> — browser may apply faux-bold to math.")
    if not has_stix_text:
        warnings.append("STIX Two Text is not embedded — bold/italic math may fall back to system fonts.")
    if raw_underscores:
        warnings.append(
            f"Found {len(raw_underscores)} text node(s) with literal '_' — replace with <tspan dy=\"...\"> subscripts."
        )
    if loupe_crowding:
        samples = ", ".join(f"'{c['text']}' ({c['clearance_px']} px)" for c in loupe_crowding[:3])
        warnings.append(
            f"Loupe circle-chord crowding (< 10 px from inner bezel): {samples}. "
            "Move text closer to vertical center or shorten title."
        )

    return {
        "svg_path": str(svg_path.resolve()),
        "viewbox_px": [w_px, h_px],
        "print_size_in": [round(target_width_in, 3), round(target_width_in * (h_px / w_px), 3)],
        "pt_per_px": round(pt_per_px, 4),
        "min_primary_pt": min(primary_pt) if primary_pt else None,
        "min_all_pt": min(all_pt) if all_pt else None,
        "max_pt": max(all_pt) if all_pt else None,
        "has_font_synthesis_none": has_font_synthesis_none,
        "has_stix_two_text": has_stix_text,
        "raw_underscore_samples": raw_underscores[:5],
        "loupe_crowding": loupe_crowding,
        "warnings": warnings,
        "status": "PASS" if not warnings else "NEEDS_POLISH",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit SVG print readability and loupe chord geometry.")
    parser.add_argument("svg", type=Path, help="Input SVG file")
    parser.add_argument("--width-in", type=float, default=7.16, help="Printed width in inches (IEEE figure*=7.16)")
    args = parser.parse_args()

    report = audit_svg(args.svg, target_width_in=args.width_in)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    sys.exit(0 if report["status"] == "PASS" else 2)


if __name__ == "__main__":
    main()
