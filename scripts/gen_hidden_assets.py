#!/usr/bin/env python3
"""Regenerate the hidden club's own link-preview card and touch icon.
Never touches the main site's assets (social-card.png, favicon.svg).

Usage: python3 scripts/gen_hidden_assets.py ["tagline"]
Needs a headless Chromium (CHROME_PATH, or the same lookup as gen_social_card.py).
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_social_card import ASSETS, find_chrome  # noqa: E402

TAGLINE = sys.argv[1] if len(sys.argv) > 1 else "Monster romance book club · 18+"
chrome = find_chrome()


def shot(src: Path, out: Path, w: int, h: int):
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", f"--screenshot={out}",
                    f"--window-size={w},{h}", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"file://{src}"], check=True, capture_output=True)


tmp = ASSETS / "_after-dark-card-rendered.html"
tmp.write_text((ASSETS / "after-dark-card-source.html").read_text().replace("__TAGLINE__", TAGLINE))
shot(tmp, ASSETS / "after-dark-card.png", 1200, 630)
tmp.unlink()
shot(ASSETS / "after-dark-favicon.svg", ASSETS / "after-dark-apple-touch-icon.png", 180, 180)
print("Wrote after-dark-card.png and after-dark-apple-touch-icon.png")
