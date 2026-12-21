#!/usr/bin/env python3
"""Regenerate assets/social-card.png (the Discord/link-preview image) with
a new tagline, e.g. for the month's theme in a different language.

Usage:
    python scripts/gen_social_card.py "muerde de vuelta"

Requires a headless Chromium/Chrome binary. Set CHROME_PATH to point at one
if it isn't found automatically (e.g. Playwright's bundled browser under
$PLAYWRIGHT_BROWSERS_PATH, or a system chromium/google-chrome install).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS = REPO_ROOT / "assets"
SOURCE_TEMPLATE = ASSETS / "social-card-source.html"
RENDERED_HTML = ASSETS / "_social-card-rendered.html"
OUTPUT_PNG = ASSETS / "social-card.png"


def find_chrome() -> str:
    if os.environ.get("CHROME_PATH"):
        return os.environ["CHROME_PATH"]
    for name in ("chromium", "chromium-browser", "google-chrome", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    pw_dir = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers"))
    if pw_dir.exists():
        candidates = sorted(pw_dir.glob("chromium-*/chrome-linux/chrome"))
        if candidates:
            return str(candidates[-1])
    raise RuntimeError(
        "No Chromium/Chrome binary found. Set CHROME_PATH to one, "
        "e.g. CHROME_PATH=/path/to/chrome python scripts/gen_social_card.py '...'"
    )


SANTA_HAT = (
    '<svg style="position:absolute;left:50%;top:-34px;width:104px;height:84px;'
    'transform:translateX(-46%) rotate(14deg);filter:none" viewBox="0 0 104 84">'
    '<path d="M10 66C14 30 40 6 74 12c-12 8-16 20-14 30 4 8 14 14 30 24z" fill="#d62828"/>'
    '<rect x="4" y="58" width="96" height="20" rx="10" fill="#f6f6f9"/>'
    '<circle cx="76" cy="12" r="10" fill="#f6f6f9"/></svg>'
)

# Splatterpunk: a punk mohawk on the skull plus a blood splatter on the cheek.
MOHAWK = (
    '<svg style="position:absolute;left:50%;top:-40px;width:92px;height:64px;'
    'transform:translateX(-50%);filter:none" viewBox="0 0 92 64">'
    '<defs><linearGradient id="mh" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ff6b8b"/><stop offset="1" stop-color="#d62828"/></linearGradient></defs>'
    '<path d="M6 62 L12 22 L20 44 L27 6 L36 40 L46 0 L56 40 L65 6 L72 44 L80 22 L86 62 Z" fill="url(#mh)"/>'
    '</svg>'
)
BLOOD_SPLAT = (
    '<svg style="position:absolute;left:50%;top:44px;width:64px;height:64px;'
    'transform:translateX(-4%) rotate(-12deg);filter:none" viewBox="0 0 64 64">'
    '<path d="M30 6c4 0 5 8 9 9 5 1 14-4 15 2 1 5-7 8-6 13 1 5 9 8 5 13-4 4-10-1-14 3-3 3-1 11-7 11-5 0-3-8-7-11-5-3-13 0-14-6-1-5 7-6 8-11 1-4-7-8-3-13 4-4 10 3 14-1 2-3 0-9 0-9z" fill="#c1121f" opacity="0.92"/>'
    '<circle cx="8" cy="12" r="3" fill="#c1121f"/><circle cx="57" cy="40" r="2.5" fill="#c1121f"/></svg>'
)


def main():
    argv = sys.argv[1:]
    icon = "\U0001F480"  # skull, the default
    if "--icon" in argv:
        i = argv.index("--icon")
        if i + 1 >= len(argv):
            print("--icon needs an emoji", file=sys.stderr)
            sys.exit(1)
        icon = argv[i + 1]
        del argv[i:i + 2]
    splatterpunk = "--splatterpunk" in argv
    args = [a for a in argv if a not in ("--santa-hat", "--splatterpunk")]
    santa_hat = "--santa-hat" in argv
    if len(args) != 1:
        print(f"Usage: python {sys.argv[0]} \"tagline text\" [--santa-hat | --splatterpunk] [--icon EMOJI]", file=sys.stderr)
        sys.exit(1)
    tagline = args[0]

    chrome = find_chrome()

    html = SOURCE_TEMPLATE.read_text().replace("__TAGLINE__", tagline).replace("__HAT__", SANTA_HAT if santa_hat else (MOHAWK if splatterpunk else "")).replace("__ICON__", icon).replace("__SPLAT__", BLOOD_SPLAT if splatterpunk else "")
    RENDERED_HTML.write_text(html)

    subprocess.run(
        [
            chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
            f"--screenshot={OUTPUT_PNG}", "--window-size=1200,630",
            "--hide-scrollbars", "--force-device-scale-factor=1",
            f"file://{RENDERED_HTML}",
        ],
        check=True,
        capture_output=True,
    )
    RENDERED_HTML.unlink()
    print(f"Wrote {OUTPUT_PNG} with tagline: {tagline!r}")


if __name__ == "__main__":
    main()
