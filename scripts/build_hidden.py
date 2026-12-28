#!/usr/bin/env python3
"""Build the hidden side-club pages under /<HIDDEN_DIR>/.

Reuses the main site's templates and renderers (scripts/build.py) but reads
months from data/<HIDDEN_DIR>/months/ and writes to <HIDDEN_DIR>/ so nothing
here touches the main site's files. The pages are:

  <dir>/index.html            current month (books to vote on)
  <dir>/archive/index.html    all months
  <dir>/archive/<slug>.html   one snapshot per month
  <dir>/tropes.html           every trope across all months (only if SHOW_TROPES_PAGE)

The section is "hidden" in the sense that nothing on the main site links to
it and every page carries a noindex tag. It is NOT access-controlled: anyone
with the URL can open it, and the files are in the repo.

Usage: python3 scripts/build_hidden.py [data/<dir>/months/YYYY-MM-slug.json]
With no argument, the newest month file is the current month.
"""
import html as _h
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

# ---- Config: change these to rename/restyle the hidden club -----------------
HIDDEN_DIR = "daddy"                       # URL path: finalgirlsbookclub.com/daddy/
CLUB_WORDS = ("Final Girls", "After Dark")  # big title on each page
ACCENT, ACCENT_SOFT = "#e0409a", "#ffc2e4"
SHOW_TROPES_PAGE = False  # flip to True to build and link the Tropes page again
VISIT_PATH = "finalgirlsbookclub.moxed42.afterdark"  # separate count from the main site
# -----------------------------------------------------------------------------

import hashlib  # noqa: E402

ROOT = build.REPO_ROOT
OUT = ROOT / HIDDEN_DIR
MONTHS = ROOT / "data" / HIDDEN_DIR / "months"
URL = f"{build.BASE_URL}{HIDDEN_DIR}/"

_CARD = ROOT / "assets" / "after-dark-card.png"
CARD_URL = f"{build.BASE_URL}assets/after-dark-card.png?v={hashlib.md5(_CARD.read_bytes()).hexdigest()[:8]}"
PREVIEW_DESC = "After-hours book club picks. 18+."
FAVICON = "after-dark-favicon.svg"

build.MONTHS_DIR = MONTHS  # load_month/find_next_coming_soon/archive index read this

EXTRA_CSS = f"""
    :root {{ --accent: {ACCENT}; --accent-soft: {ACCENT_SOFT};
      --bg: #12040e; --bg-alt: #1d0818; --card-bg: #230b1d; }}
    body {{ background: radial-gradient(1100px 600px at 80% -10%, #4a0f3a 0%, transparent 60%),
                        radial-gradient(900px 500px at 0% 110%, #2a0a3d 0%, transparent 60%), #0d0309 !important; }}
    .club-name, h1 {{ font-family: Georgia, "Times New Roman", serif; font-style: italic; }}
    .book-card {{ border-color: {ACCENT}55 !important; box-shadow: 0 0 28px {ACCENT}14; }}
    .trope-chip {{
      display: inline-block; margin: 2px 4px 2px 0; padding: 2px 9px;
      border-radius: 999px; font-size: 0.78rem;
      border: 1px solid {ACCENT}88; color: {ACCENT_SOFT};
      background: {ACCENT}1f;
    }}
    .heat-line .heat-flames {{ letter-spacing: 1px; }}
"""


def swap(text: str, old: str, new: str, count: int = 1) -> str:
    """str.replace that fails loudly if a template changed under us."""
    if old not in text:
        raise RuntimeError(f"build_hidden: expected text not found: {old[:70]!r}")
    return text.replace(old, new, count)


def nav(prefix: str, active: str) -> str:
    items = [("current", "Current", f"{prefix}index.html"),
             ("archive", "Archive", f"{prefix}archive/index.html"),
             ] + ([("tropes", "Tropes", f"{prefix}tropes.html")] if SHOW_TROPES_PAGE else [])
    return "".join(
        f'      <a href="{href}"' + (' class="active"' if key == active else "") + f'>{label}</a>\n'
        for key, label, href in items
    )


def transform(page: str, *, prefix: str, active: str, title: str, assets_up: str | None = None) -> str:
    """Turn a main-site page into a hidden-club page.
    prefix: relative path from this page to the hidden root ('' or '../')."""
    # nav links (drop Stats/Polls/Themes) and the shared visit counter
    page = re.sub(r'(<nav class="site-nav">\n).*?(      <span class="visit-counter">)',
                  lambda m: m.group(1) + nav(prefix, active) + m.group(2), page, count=1, flags=re.S)
    page = swap(page, "path=finalgirlsbookclub.moxed42&label=visits&labelColor=%23111221&countColor=%23f54545",
                f"path={VISIT_PATH}&label=visits&labelColor=%231d0818&countColor=%23{ACCENT.lstrip('#')}")
    # share button points at the hidden URL
    page = swap(page, 'var SHARE_URL = "https://finalgirlsbookclub.com/";', f'var SHARE_URL = "{URL}";')
    page = swap(page, "Final Girls Book Club: monthly horror picks.", "Final Girls After Dark")
    # link preview: own card/title/description (the main site's card is never used here);
    # crawlers are asked not to index
    page = page.replace(build.SOCIAL_CARD_URL, CARD_URL)
    page = swap(page, '<meta property="og:site_name" content="Final Girls Book Club">',
                f'<meta property="og:site_name" content="{" ".join(CLUB_WORDS)}">')
    for prop in ('property="og:title"', 'name="twitter:title"'):
        page = re.sub(rf'(<meta {prop} content=")[^"]*(")', lambda m: m.group(1) + _h.escape(title) + m.group(2), page)
    for prop in ('property="og:description"', 'name="twitter:description"'):
        page = re.sub(rf'(<meta {prop} content=")[^"]*(")', lambda m: m.group(1) + PREVIEW_DESC + m.group(2), page)
    page = page.replace("apple-touch-icon.png", "after-dark-apple-touch-icon.png")
    page = swap(page, '<meta name="viewport"', '<meta name="robots" content="noindex, nofollow, noarchive">\n  <meta name="viewport"')
    page = re.sub(r"<title>.*?</title>", f"<title>{_h.escape(title)}</title>", page, count=1)
    page = swap(page, "</style>\n</head>", EXTRA_CSS + "  </style>\n</head>")
    page = swap(page, "#f54545", ACCENT) if 'name="theme-color"' in page else page
    # big title
    page = re.sub(r"<span>Final Girls</span> <span>Book Club</span>",
                  f"<span>{CLUB_WORDS[0]}</span> <span>{CLUB_WORDS[1]}</span>", page)
    # no "Novels" title on this site; keep the italic line under it
    page = re.sub(r'        <h2 class="section-title">Novels</h2>\n', "", page, count=1)
    if assets_up:
        page = page.replace("../assets/", assets_up)
    page = page.replace("assets/favicon.svg", f"assets/{FAVICON}")
    return page


def extras_html(book: dict) -> str:
    """Heat line + trope chips, injected into a book card."""
    out = ""
    heat = book.get("heat")
    if heat is not None:
        # romance.io's steam scale (https://www.romance.io/steamrating)
        scale = {1: "glimpses and kisses", 2: "behind closed doors", 3: "open door",
                 4: "explicit open door", 5: "explicit and plentiful"}
        note = book.get("heat_note", scale.get(int(heat), ""))
        out += (
            '          <p class="origin heat-line">\n'
            '            <span class="origin-label">Heat:</span>\n'
            f'            <span class="heat-flames">{"🔥" * int(heat)}</span> {int(heat)}/5'
            + (f' — {_h.escape(note)}' if note else "") + "\n          </p>\n"
        )
    else:
        out += (
            '          <p class="origin heat-line">\n'
            '            <span class="origin-label">Heat:</span>\n'
            '            Unconfirmed\n          </p>\n'
        )
    tropes = book.get("tropes")
    if tropes:
        chips = "".join(f'<span class="trope-chip">{_h.escape(t)}</span>' for t in tropes)
        out += (
            '          <p class="origin">\n'
            '            <span class="origin-label">Tropes:</span>\n'
            f'            {chips}\n          </p>\n'
        )
    return out


_orig_card = build.render_book_card


def card_with_extras(book, month_label, assets_prefix="assets/"):
    card = _orig_card(book, month_label, assets_prefix)
    card, n = re.subn(r'                <span class="meta-pill">[^<]*[Dd]ebut[^<]*</span>\n', "", card)
    if n != 1:
        raise RuntimeError("build_hidden: debut pill not found in book card")
    card, n = re.subn(r'              <div class="book-type-tag">[^<]*</div>\n', "", card)
    if n != 1:
        raise RuntimeError("build_hidden: type pill not found in book card")
    # the origin paragraph is replaced by heat/trope lines (or nothing)
    card, n = re.subn(r'          <p class="origin">\n            <span class="origin-label">Origin:</span>.*?</p>\n',
                      lambda m: extras_html(book), card, count=1, flags=re.S)
    if n != 1:
        raise RuntimeError("build_hidden: origin paragraph not found in book card")
    return card


build.render_book_card = card_with_extras


def render_tropes_page() -> str:
    by_trope: dict[str, list] = {}
    for path in sorted(MONTHS.glob("*.json"), reverse=True):
        month = json.loads(path.read_text())
        for book in month.get("novels", []) + month.get("short_works", []):
            for t in book.get("tropes", []):
                by_trope.setdefault(t.strip().lower(), []).append((month, book))
    if not by_trope:
        sections = '    <p style="color:#a2a2bf">No tropes yet — they show up once picks have been added.</p>\n'
    else:
        parts = []
        for trope, entries in sorted(by_trope.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            lis = "\n".join(
                f'      <li><a href="archive/{m["slug"]}.html">{_h.escape(b["title"])}</a>'
                f'<div class="winner">{_h.escape(b["author"])} · {_h.escape(m["month_label"])}</div></li>'
                for m, b in entries
            )
            parts.append(f'    <h2 class="year-heading">{_h.escape(trope.title())} ({len(entries)})</h2>\n'
                         f'    <ul class="month-list">\n{lis}\n    </ul>\n')
        sections = "\n".join(parts)
    page = (build.TEMPLATES / "archive_index.html").read_text()
    page = (page.replace("__ARCHIVE_SECTIONS__", sections)
                .replace("__SOCIAL_CARD_URL__", build.SOCIAL_CARD_URL)
                .replace("__PAGE_URL__", f"{URL}tropes.html"))
    page = transform(page, prefix="", active="tropes",
                     title=f"{' '.join(CLUB_WORDS)} · Tropes")
    return swap(page, "</span> — Archive</h1>", "</span> — Tropes</h1>")


def main():
    files = sorted(MONTHS.glob("*.json"))
    if not files:
        sys.exit(f"No month files in {MONTHS}")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else files[-1]
    month = build.load_month(path)
    OUT.mkdir(exist_ok=True)
    (OUT / "archive").mkdir(exist_ok=True)
    title = f"{' '.join(CLUB_WORDS)} · {month.get('theme') or month['month_label']}"

    nav_ctx = {"home": "index.html", "archive": "archive/index.html", "stats": "", "polls": "",
               "themes": "", "active": "home"}
    page = build.render_page(month, page_url=URL, favicon_href=f"../assets/{FAVICON}",
                             nav_ctx=nav_ctx, is_current=True)
    (OUT / "index.html").write_text(transform(page, prefix="", active="current", title=title))
    print(f"Wrote {OUT / 'index.html'}")

    def has_picks(slug):
        if slug == month["slug"]:
            return True
        d = json.loads((MONTHS / f"{slug}.json").read_text())
        return bool(d.get("novels")) or bool(d.get("short_works"))

    slugs = sorted(p.stem for p in MONTHS.glob("*.json") if has_picks(p.stem))
    i = slugs.index(month["slug"])

    def label(slug):
        return json.loads((MONTHS / f"{slug}.json").read_text())["month_label"]

    links = [f'<a class="nav-prev" href="{slugs[i-1]}.html">← {label(slugs[i-1])}</a>' if i > 0
             else '<span class="nav-prev nav-disabled">← Start of archive</span>',
             '<a class="nav-index" href="index.html">All months</a>',
             f'<a class="nav-next" href="{slugs[i+1]}.html">{label(slugs[i+1])} →</a>' if i < len(slugs) - 1
             else '<span class="nav-next nav-disabled">Most recent →</span>']
    nav_block = '    <nav class="month-nav">\n' + "".join(f"      {l}\n" for l in links) + '    </nav>\n\n'
    snap = build.render_page(
        month, page_url=f"{URL}archive/{month['slug']}.html", favicon_href=f"../../assets/{FAVICON}",
        nav_block=nav_block, nav_ctx={**nav_ctx, "active": "archive"})
    (OUT / "archive" / f"{month['slug']}.html").write_text(
        transform(snap, prefix="../", active="archive", title=title))
    print(f"Wrote archive/{month['slug']}.html")

    idx = build.render_archive_index()
    idx = transform(idx, prefix="../", active="archive", assets_up="../../assets/",
                    title=f"{' '.join(CLUB_WORDS)} · Archive")
    (OUT / "archive" / "index.html").write_text(idx)
    print("Wrote archive/index.html")

    if SHOW_TROPES_PAGE:
        (OUT / "tropes.html").write_text(render_tropes_page())
        print("Wrote tropes.html")
    elif (OUT / "tropes.html").exists():
        (OUT / "tropes.html").unlink()
        print("Removed tropes.html (SHOW_TROPES_PAGE is off)")


if __name__ == "__main__":
    main()
