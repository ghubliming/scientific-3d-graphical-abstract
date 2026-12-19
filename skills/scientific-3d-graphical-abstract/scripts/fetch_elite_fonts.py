"""Download official publication OTF fonts (STIX Two Text, STIX Two Math, IBM Plex Sans).

Zero third-party dependencies (Python 3.9+ stdlib only).

Usage:
    python fetch_elite_fonts.py --out ./fonts
"""

from __future__ import annotations

import argparse
import urllib.request
from pathlib import Path

STIX_BASE = "https://cdn.jsdelivr.net/gh/stipub/stixfonts@v2.13/fonts/static_otf/"
PLEX_BASE = "https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/otf/"

FONT_MANIFEST: list[tuple[str, str]] = [
    ("STIXTwoText-Regular.otf", STIX_BASE + "STIXTwoText-Regular.otf"),
    ("STIXTwoText-Medium.otf", STIX_BASE + "STIXTwoText-Medium.otf"),
    ("STIXTwoText-SemiBold.otf", STIX_BASE + "STIXTwoText-SemiBold.otf"),
    ("STIXTwoText-Bold.otf", STIX_BASE + "STIXTwoText-Bold.otf"),
    ("STIXTwoText-Italic.otf", STIX_BASE + "STIXTwoText-Italic.otf"),
    ("STIXTwoText-BoldItalic.otf", STIX_BASE + "STIXTwoText-BoldItalic.otf"),
    ("STIXTwoMath-Regular.otf", STIX_BASE + "STIXTwoMath-Regular.otf"),
    ("IBMPlexSans-Regular.otf", PLEX_BASE + "IBMPlexSans-Regular.otf"),
    ("IBMPlexSans-Medium.otf", PLEX_BASE + "IBMPlexSans-Medium.otf"),
    ("IBMPlexSans-SemiBold.otf", PLEX_BASE + "IBMPlexSans-SemiBold.otf"),
    ("IBMPlexSans-Bold.otf", PLEX_BASE + "IBMPlexSans-Bold.otf"),
    ("IBMPlexSans-Italic.otf", PLEX_BASE + "IBMPlexSans-Italic.otf"),
]


def fetch_fonts(out_dir: Path, force: bool = False) -> dict[str, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    sizes: dict[str, int] = {}
    for fname, url in FONT_MANIFEST:
        dst = out_dir / fname
        if force or not dst.exists() or dst.stat().st_size == 0:
            urllib.request.urlretrieve(url, dst)
        sizes[fname] = dst.stat().st_size
    return sizes


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch official STIX Two + IBM Plex Sans OTF fonts.")
    parser.add_argument("--out", type=Path, default=Path("./fonts"), help="Target directory for .otf files")
    parser.add_argument("--force", action="store_true", help="Re-download existing files")
    args = parser.parse_args()

    sizes = fetch_fonts(args.out, force=args.force)
    for fn, sz in sizes.items():
        print(f"  {fn:30s} {sz:>10,d} bytes")
    print(f"Done: {len(sizes)} OTF fonts ready in {args.out.resolve()}")


if __name__ == "__main__":
    main()
