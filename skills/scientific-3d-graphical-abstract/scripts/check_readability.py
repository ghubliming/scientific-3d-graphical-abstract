"""Audit an SVG figure's printed font readability for IEEE / Nature / journal widths.

Checks:
  - Printed point size (pt) of primary <text> labels vs. target journal width (default 7.16 in).
  - Presence of `font-synthesis: none` (prevents ugly browser faux-bold on math fonts).
  - Presence of embedded STIX Two Text OTF fonts.
  - Raw literal underscores `_` in visible math text nodes.

Zero third-party dependencies (Python 3.9+ stdlib only).

Usage:
    python check_readability.py path/to/figure.svg --width-in 7.16
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_svg_to_pdf import parse_svg_dimensions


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
        "warnings": warnings,
        "status": "PASS" if not warnings else "NEEDS_POLISH",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit SVG print readability at target journal width.")
    parser.add_argument("svg", type=Path, help="Input SVG file")
    parser.add_argument("--width-in", type=float, default=7.16, help="Printed width in inches (IEEE figure*=7.16)")
    args = parser.parse_args()

    report = audit_svg(args.svg, target_width_in=args.width_in)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    sys.exit(0 if report["status"] == "PASS" else 2)


if __name__ == "__main__":
    main()
