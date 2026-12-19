"""Compile a vector SVG into an exact-width IEEE/journal vector PDF + 300-DPI PNG preview.

Uses headless Google Chrome / Microsoft Edge / Chromium for pixel-exact CSS + SVG2 + OTF
vector PDF export (supporting embedded @font-face, mix-blend-mode, filters, and gradients),
and pdftoppm (Poppler / MiKTeX / TeX Live) for 300-DPI visual-audit PNG previews.

Zero third-party Python dependencies (Python 3.9+ stdlib only).

Usage:
    python render_svg_to_pdf.py figure.svg --width-in 7.16 --dpi 300
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


def find_browser() -> Path:
    candidates = [
        # Windows
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        # macOS
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
        Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
    ]
    for c in candidates:
        if c.exists():
            return c
    for cmd in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge"):
        hit = shutil.which(cmd)
        if hit:
            return Path(hit)
    raise FileNotFoundError(
        "No Chrome/Edge/Chromium executable found. Install Chrome or Edge, or pass --browser PATH."
    )


def parse_svg_dimensions(svg_text: str) -> tuple[float, float]:
    m_vb = re.search(r'viewBox\s*=\s*"\s*[-0-9.]+\s+[-0-9.]+\s+([0-9.]+)\s+([0-9.]+)\s*"', svg_text)
    if m_vb:
        return float(m_vb.group(1)), float(m_vb.group(2))
    m_w = re.search(r'\bwidth\s*=\s*"([0-9.]+)', svg_text)
    m_h = re.search(r'\bheight\s*=\s*"([0-9.]+)', svg_text)
    if m_w and m_h:
        return float(m_w.group(1)), float(m_h.group(1))
    raise ValueError("Could not determine SVG width/height from viewBox or width/height attributes.")


def wrap_html(svg_text: str, w_px: float, h_px: float, w_in: float, h_in: float, title: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
  html, body {{ margin: 0; padding: 0; background: #ffffff; }}
  .frame {{ width: {w_px:.2f}px; margin: 0 auto; }}
  svg {{ display: block; width: {w_px:.2f}px; height: {h_px:.2f}px; }}
  @media print {{
    @page {{ size: {w_in:.4f}in {h_in:.4f}in; margin: 0; }}
    html, body {{ background: #ffffff; }}
    .frame {{ width: {w_in:.4f}in; margin: 0; }}
    svg {{ width: {w_in:.4f}in; height: {h_in:.4f}in; }}
  }}
</style>
</head>
<body>
<div class="frame">
{svg_text}
</div>
</body>
</html>
"""


def render_svg(
    svg_path: Path,
    width_in: float = 7.16,
    dpi: int = 300,
    browser_path: Path | None = None,
    make_png: bool = True,
) -> dict[str, object]:
    svg_path = svg_path.resolve()
    svg_text = svg_path.read_text(encoding="utf-8")
    w_px, h_px = parse_svg_dimensions(svg_text)
    h_in = width_in * (h_px / w_px)

    html_path = svg_path.with_suffix(".html")
    pdf_path = svg_path.with_suffix(".pdf")
    png_path = svg_path.with_suffix(".png")

    html_path.write_text(wrap_html(svg_text, w_px, h_px, width_in, h_in, svg_path.stem), encoding="utf-8")

    browser = browser_path if browser_path else find_browser()
    subprocess.run(
        [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    png_created = False
    png_method = None
    if make_png:
        pdftoppm = shutil.which("pdftoppm")
        if pdftoppm:
            subprocess.run(
                [pdftoppm, "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(svg_path.with_suffix(""))],
                check=True,
            )
            png_created = png_path.exists()
            png_method = "pdftoppm"
        else:
            # Fallback: headless Chromium high-DPI screenshot if pdftoppm is absent
            scale = max(1.0, dpi / 96.0)
            subprocess.run(
                [
                    str(browser),
                    "--headless=new",
                    "--disable-gpu",
                    f"--window-size={int(round(w_px))},{int(round(h_px))}",
                    f"--force-device-scale-factor={scale:.2f}",
                    f"--screenshot={png_path}",
                    html_path.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            png_created = png_path.exists()
            png_method = "chromium-screenshot"

    return {
        "svg": str(svg_path),
        "html": str(html_path),
        "pdf": str(pdf_path),
        "png": str(png_path) if png_created else None,
        "png_method": png_method,
        "viewbox_px": [w_px, h_px],
        "print_size_in": [round(width_in, 4), round(h_in, 4)],
        "pt_per_px": round((width_in * 72.0) / w_px, 4),
        "pdf_bytes": pdf_path.stat().st_size if pdf_path.exists() else 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Render vector SVG to exact-width journal PDF + PNG.")
    parser.add_argument("svg", type=Path, help="Input SVG file")
    parser.add_argument("--width-in", type=float, default=7.16, help="Printed PDF width in inches (IEEE figure*=7.16, single-col=3.5)")
    parser.add_argument("--dpi", type=int, default=300, help="Preview PNG DPI")
    parser.add_argument("--browser", type=Path, default=None, help="Optional Chrome/Edge executable path")
    parser.add_argument("--no-png", action="store_true", help="Skip PNG preview generation")
    args = parser.parse_args()

    res = render_svg(args.svg, width_in=args.width_in, dpi=args.dpi, browser_path=args.browser, make_png=not args.no_png)
    print(f"PDF: {res['pdf']} ({res['pdf_bytes']:,} bytes) | Print size: {res['print_size_in'][0]} x {res['print_size_in'][1]} in")
    if res["png"]:
        print(f"PNG: {res['png']} (via {res['png_method']})")


if __name__ == "__main__":
    main()
