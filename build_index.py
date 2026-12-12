#!/usr/bin/env python3
"""Regenerate the briefs hub index.html from the copied collection folders."""

from __future__ import annotations

import html
import re
import sys
from datetime import date, timedelta
from pathlib import Path

COLLECTIONS = [
    {
        "id": "tech",
        "dir": "tech",
        "title": "Japan Tech",
        "cadence": "Weekly",
        "blurb": "Homegrown stories from Japanese tech outlets, with English summaries and links to the originals.",
        "full_label": "Open the full Japan Tech site",
    },
    {
        "id": "car",
        "dir": "car",
        "title": "Japan Car",
        "cadence": "Weekly",
        "blurb": "A weekly roundup of Japanese car news, from new models and policy to motorsport.",
        "full_label": "Open the full Japan Car site",
    },
    {
        "id": "steam",
        "dir": "steam",
        "title": "Steam Deck & Steam Machine",
        "cadence": "Daily",
        "blurb": "A daily brief on Valve Steam Deck and Steam Machine gaming, drawn from multiple sources.",
        "full_label": "Open the full Steam Deck site",
    },
    {
        "id": "spies",
        "dir": "spies",
        "title": "Spies vs Aliens Brief",
        "cadence": "Daily",
        "blurb": "A daily tinfoil-hat brief on UFOs and UAP, spies and secrets, ancient mysteries, the paranormal and wild tech.",
        "full_label": "Open the full Spies vs Aliens site",
    },
    {
        "id": "adam",
        "dir": "adam",
        "title": "Adam Curry Brief",
        "cadence": "Mon & Thu",
        "blurb": "A Monday and Thursday digest of Adam Curry's shows, newsletter, blog and Mastodon, with short summaries and links to the originals.",
        "full_label": "Open the full Adam Curry Brief site",
    },
]

WEEK_BLOCK_RE = re.compile(
    r'<section\s+class="week-block"[^>]*?id="([^"]+)"[^>]*>(.*?)</section>',
    re.I | re.S,
)
H2_RE = re.compile(r"<h2[^>]*>(.*?)</h2>", re.I | re.S)
WEEK_NOTE_RE = re.compile(r'<p\s+class="week-note"[^>]*>(.*?)</p>', re.I | re.S)
CARD_RE = re.compile(
    r'<a\s+class="(?:story-card|day-card)[^"]*"\s+href="([^"]+)"\s*>(.*?)</a>',
    re.I | re.S,
)
IMG_RE = re.compile(r'<img\s+[^>]*src="([^"]+)"[^>]*>', re.I | re.S)
TAG_RE = re.compile(r'<span\s+class="tag"[^>]*>(.*?)</span>', re.I | re.S)
TIME_RE = re.compile(
    r'<time[^>]*datetime="([^"]+)"[^>]*>.*?</time>',
    re.I | re.S,
)
H3_RE = re.compile(r"<h3[^>]*>(.*?)</h3>", re.I | re.S)
H1_RE = re.compile(r'<h1[^>]*class="story-title"[^>]*>(.*?)</h1>', re.I | re.S)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.I | re.S)
P_RE = re.compile(r"<p[^>]*>(.*?)</p>", re.I | re.S)
SOURCE_RE = re.compile(r'<span\s+class="source"[^>]*>(.*?)</span>', re.I | re.S)
META_SPAN_RE = re.compile(
    r'<div\s+class="story-card-meta"[^>]*>(.*?)</div>',
    re.I | re.S,
)
INNER_SPAN_RE = re.compile(r"<span(?![^>]*class=\"tag\")[^>]*>(.*?)</span>", re.I | re.S)
TAGS_STRIP_RE = re.compile(r"<[^>]+>")
DATE_IN_NAME_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def strip_tags(text: str) -> str:
    text = TAGS_STRIP_RE.sub("", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def join_url(prefix: str, href: str) -> str:
    href = href.strip()
    if not href or href.startswith(("http://", "https://", "mailto:", "#")):
        return href
    if href.startswith("/"):
        return href.lstrip("/")
    return f"{prefix.rstrip('/')}/{href.lstrip('./')}"


def monday_of(d: date) -> date:
    return d - timedelta(days=d.weekday())


def parse_iso_date(value: str | None) -> date | None:
    if not value:
        return None
    value = value.strip()[:10]
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def format_month_day(d: date, with_year: bool = False) -> str:
    text = d.strftime("%b ") + str(d.day)
    if with_year:
        text += d.strftime(", %Y")
    return text


def format_long_date(d: date) -> str:
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


def format_week_label(monday: date) -> str:
    sunday = monday + timedelta(days=6)
    if monday.year == sunday.year and monday.month == sunday.month:
        return f"Week of {format_month_day(monday)}–{str(sunday.day)}{sunday.strftime(', %Y')}"
    if monday.year == sunday.year:
        return f"Week of {format_month_day(monday)}–{format_month_day(sunday, True)}"
    return f"Week of {format_month_day(monday, True)}–{format_month_day(sunday, True)}"


def first_time(html_text: str) -> str | None:
    match = TIME_RE.search(html_text)
    return match.group(1).strip()[:10] if match else None


def enrich_from_page(root: Path, rel_href: str, item: dict) -> None:
    path = root / rel_href
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if not item.get("date"):
        item["date"] = first_time(text)
    if not item.get("source"):
        match = SOURCE_RE.search(text)
        if match:
            item["source"] = strip_tags(match.group(1))
    if not item.get("title"):
        match = H1_RE.search(text) or TITLE_RE.search(text)
        if match:
            title = strip_tags(match.group(1))
            title = re.sub(r"\s+[—–-]\s+Japan (Tech|Car) News\s*$", "", title)
            title = re.sub(r"\s+[—–-]\s+Steam Deck News\s*$", "", title)
            title = re.sub(r"\s+[—–-]\s+Spies vs Aliens Brief\s*$", "", title)
            item["title"] = title
    if not item.get("teaser"):
        match = re.search(r'<p\s+class="summary"[^>]*>(.*?)</p>', text, re.I | re.S)
        if not match:
            match = re.search(r'<div\s+class="summary"[^>]*>\s*<p[^>]*>(.*?)</p>', text, re.I | re.S)
        if match:
            item["teaser"] = strip_tags(match.group(1))
        else:
            match = re.search(r'<p\s+class="lede"[^>]*>(.*?)</p>', text, re.I | re.S)
            if match:
                item["teaser"] = strip_tags(match.group(1))
            else:
                paras = [strip_tags(p) for p in P_RE.findall(text)]
                paras = [p for p in paras if p and "Skip to content" not in p and "All briefs" not in p]
                item["teaser"] = paras[0] if paras else ""
    if not item.get("image"):
        match = re.search(
            r'<img\s+[^>]*class="[^"]*hero[^"]*"[^>]*src="([^"]+)"',
            text,
            re.I,
        )
        if not match:
            match = IMG_RE.search(text)
        if match:
            item["image"] = join_url(str(Path(rel_href).parent).replace("\\", "/"), match.group(1))
            alt = re.search(r'alt="([^"]*)"', match.group(0))
            item["image_alt"] = html.unescape(alt.group(1)) if alt else item.get("title") or ""


def parse_card(inner: str, href: str, prefix: str, week_title: str, week_id: str, week_note: str) -> dict:
    img_m = IMG_RE.search(inner)
    image = join_url(prefix, img_m.group(1)) if img_m else ""
    alt = ""
    if img_m:
        alt_m = re.search(r'alt="([^"]*)"', img_m.group(0))
        alt = html.unescape(alt_m.group(1)) if alt_m else ""
    tags = [strip_tags(t) for t in TAG_RE.findall(inner)]
    tags = [t for t in tags if t]
    source = ""
    meta = META_SPAN_RE.search(inner)
    if meta:
        for span in INNER_SPAN_RE.findall(meta.group(1)):
            text = strip_tags(span)
            if text and text not in tags:
                source = text
                break
    h3 = H3_RE.search(inner)
    title = strip_tags(h3.group(1)) if h3 else ""
    paras = [strip_tags(p) for p in P_RE.findall(inner)]
    teaser = next((p for p in paras if p), "")
    return {
        "href": join_url(prefix, href),
        "title": title,
        "teaser": teaser,
        "image": image,
        "image_alt": alt or title,
        "tags": tags,
        "source": source,
        "date": first_time(inner),
        "week_id": week_id,
        "week_title": week_title,
        "week_note": week_note,
    }


def parse_index(index_path: Path, prefix: str) -> list[dict]:
    if not index_path.is_file():
        return []
    text = index_path.read_text(encoding="utf-8", errors="replace")
    items: list[dict] = []
    for week_id, body in WEEK_BLOCK_RE.findall(text):
        h2 = H2_RE.search(body)
        week_title = strip_tags(h2.group(1)) if h2 else week_id
        note_m = WEEK_NOTE_RE.search(body)
        week_note = strip_tags(note_m.group(1)) if note_m else ""
        for href, inner in CARD_RE.findall(body):
            items.append(parse_card(inner, href, prefix, week_title, week_id, week_note))
    if items:
        return items
    for href, inner in CARD_RE.findall(text):
        items.append(parse_card(inner, href, prefix, "", "", ""))
    return items


def fallback_scan(root: Path, prefix: str, kind: str) -> list[dict]:
    items: list[dict] = []
    collection_root = root / prefix
    if kind == "daily":
        paths = sorted((collection_root / "days").glob("????-??-??.html"), reverse=True)
        for path in paths:
            rel = f"{prefix}/days/{path.name}"
            day = parse_iso_date(path.stem)
            monday = monday_of(day) if day else None
            items.append(
                {
                    "href": rel,
                    "title": "",
                    "teaser": "",
                    "image": "",
                    "image_alt": "",
                    "tags": [],
                    "source": "",
                    "date": path.stem,
                    "week_id": f"week-{monday.isoformat()}" if monday else "",
                    "week_title": format_week_label(monday) if monday else "",
                    "week_note": "",
                }
            )
        return items
    weeks_dir = collection_root / "weeks"
    if not weeks_dir.is_dir():
        return items
    for weekdir in sorted([p for p in weeks_dir.iterdir() if p.is_dir()], reverse=True):
        monday = parse_iso_date(weekdir.name)
        week_title = format_week_label(monday) if monday else weekdir.name
        week_id = f"week-{weekdir.name}"
        for path in sorted(weekdir.glob("*.html")):
            rel = f"{prefix}/weeks/{weekdir.name}/{path.name}"
            items.append(
                {
                    "href": rel,
                    "title": "",
                    "teaser": "",
                    "image": "",
                    "image_alt": "",
                    "tags": [],
                    "source": "",
                    "date": None,
                    "week_id": week_id,
                    "week_title": week_title,
                    "week_note": "",
                }
            )
    return items


def load_collection(root: Path, col: dict) -> list[dict]:
    prefix = col["dir"]
    items = parse_index(root / prefix / "index.html", prefix)
    if not items:
        items = fallback_scan(root, prefix, "daily" if col["id"] in ("steam", "spies", "adam") else "weekly")
    for item in items:
        item["collection_id"] = col["id"]
        item["collection_title"] = col["title"]
        enrich_from_page(root, item["href"], item)
        day = parse_iso_date(item.get("date"))
        if day is None:
            match = DATE_IN_NAME_RE.search(item.get("week_id") or "") or DATE_IN_NAME_RE.search(
                item.get("href") or ""
            )
            day = parse_iso_date(match.group(1) if match else None)
        item["date_obj"] = day
        item["date"] = day.isoformat() if day else ""
        if not item.get("week_id") and day:
            monday = monday_of(day)
            item["week_id"] = f"week-{monday.isoformat()}"
            item["week_title"] = item.get("week_title") or format_week_label(monday)
        if not item.get("title"):
            item["title"] = Path(item["href"]).stem.replace("-", " ").title()
    items.sort(key=lambda it: (it["date_obj"] or date.min, it.get("title") or ""), reverse=True)
    return items


def attr(value: str) -> str:
    return html.escape(value or "", quote=True)


def group_weeks(items: list[dict]) -> list[dict]:
    groups: list[dict] = []
    index: dict[str, dict] = {}
    for item in items:
        key = item.get("week_id") or "week-unknown"
        if key not in index:
            monday = parse_iso_date(key.replace("week-", ""))
            group = {
                "id": key,
                "title": item.get("week_title") or (format_week_label(monday) if monday else "Archive"),
                "note": item.get("week_note") or "",
                "sort": monday or item.get("date_obj") or date.min,
                "items": [],
            }
            index[key] = group
            groups.append(group)
        if item.get("week_note") and not index[key]["note"]:
            index[key]["note"] = item["week_note"]
        if item.get("week_title") and index[key]["title"] in ("Archive", key):
            index[key]["title"] = item["week_title"]
        index[key]["items"].append(item)
    groups.sort(key=lambda g: g["sort"], reverse=True)
    return groups


def render_card(item: dict, show_collection: bool = False) -> str:
    kind = item["collection_id"]
    classes = f"story-card kind-{kind}"
    if item.get("image"):
        media = (
            '        <span class="story-card-media">\n'
            f'          <img src="{attr(item["image"])}" alt="{attr(item.get("image_alt") or item["title"])}" loading="lazy" width="480" height="270">\n'
            "        </span>\n"
        )
    else:
        classes += " no-image"
        media = f'        <span class="story-card-fallback">{html.escape(item["collection_title"])}</span>\n'
    tags = []
    if show_collection:
        tags.append(f'<span class="tag kind-{kind}">{html.escape(item["collection_title"])}</span>')
    for tag in item.get("tags") or []:
        tags.append(f'<span class="tag">{html.escape(tag)}</span>')
    meta_bits = ["".join(tags)]
    if item.get("source"):
        meta_bits.append(f'<span>{html.escape(item["source"])}</span>')
    if item.get("date_obj"):
        iso = item["date_obj"].isoformat()
        meta_bits.append(f'<time datetime="{iso}">{html.escape(format_long_date(item["date_obj"]))}</time>')
    teaser = f'          <p>{html.escape(item["teaser"])}</p>\n' if item.get("teaser") else ""
    return (
        "      <li>\n"
        f'        <a class="{classes}" href="{attr(item["href"])}">\n'
        f"{media}"
        '        <span class="story-card-body">\n'
        '          <div class="story-card-meta">\n'
        f'            {"".join(meta_bits)}\n'
        "          </div>\n"
        f"          <h3>{html.escape(item['title'])}</h3>\n"
        f"{teaser}"
        "        </span>\n"
        "        </a>\n"
        "      </li>"
    )


def render_week(group: dict, show_collection: bool = False) -> str:
    note = f'      <p class="week-note">{html.escape(group["note"])}</p>\n' if group.get("note") else ""
    cards = "\n".join(render_card(it, show_collection=show_collection) for it in group["items"])
    safe_id = attr(group["id"])
    return (
        f'    <section class="week-block" id="{safe_id}" aria-labelledby="{safe_id}-title">\n'
        f'      <h2 id="{safe_id}-title">{html.escape(group["title"])}</h2>\n'
        f"{note}"
        '      <ul class="story-list">\n'
        f"{cards}\n"
        "      </ul>\n"
        "    </section>"
    )


def render_collection_panel(col: dict, items: list[dict]) -> str:
    cid = col["id"]
    if not items:
        body = '      <p class="empty-note">No entries found in this collection yet.</p>'
        archive = ""
    else:
        groups = group_weeks(items)
        latest = render_week(groups[0])
        if len(groups) > 1:
            older = "\n".join(render_week(g) for g in groups[1:])
            count = sum(len(g["items"]) for g in groups[1:])
            noun = "entry" if count == 1 else "entries"
            archive = (
                '    <details class="archive">\n'
                f"      <summary>Archive — {count} earlier {noun}</summary>\n"
                f"{older}\n"
                "    </details>\n"
            )
        else:
            archive = ""
        body = latest
    browse = f'    <p class="browse-full"><a href="{cid}/index.html">{html.escape(col["full_label"])}</a></p>\n'
    return (
        f'    <div role="tabpanel" id="panel-{cid}" data-tab-panel="{cid}" hidden aria-labelledby="tab-{cid}">\n'
        f'      <h2 class="panel-heading">{html.escape(col["title"])} archive</h2>\n'
        f"{browse}"
        f"{body}\n"
        f"{archive}"
        "    </div>"
    )


THEME_SVG = """          <svg class="theme-icon theme-icon-moon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
            <path fill="currentColor" d="M21 14.3A9 9 0 1 1 9.7 3a7 7 0 1 0 11.3 11.3z"/>
          </svg>
          <svg class="theme-icon theme-icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true" focusable="false">
            <circle cx="12" cy="12" r="4" fill="currentColor" stroke="none"/>
            <path d="M12 3v2M12 19v2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M3 12h2M19 12h2M5.6 18.4l1.4-1.4M17 7l1.4-1.4"/>
          </svg>"""


def render_index(root: Path, collected: dict[str, list[dict]]) -> str:
    all_items: list[dict] = []
    for col in COLLECTIONS:
        all_items.extend(collected[col["id"]])
    all_items.sort(key=lambda it: (it["date_obj"] or date.min, it.get("title") or ""), reverse=True)
    newest = max((it["date_obj"] for it in all_items if it.get("date_obj")), default=None)
    updated_line = f"Latest entry: {format_long_date(newest)}" if newest else "No entries found yet."

    overview_cards = []
    for col in COLLECTIONS:
        items = collected[col["id"]]
        count = len(items)
        latest = next((it["date_obj"] for it in items if it.get("date_obj")), None)
        if count == 0:
            meta = "No entries yet"
        elif latest:
            noun = "entry" if count == 1 else "entries"
            meta = f"{count} {noun} · Latest {format_long_date(latest)}"
        else:
            noun = "entry" if count == 1 else "entries"
            meta = f"{count} {noun}"
        overview_cards.append(
            "      <li>\n"
            f'        <a class="collection-card {col["id"]}" href="#{col["id"]}">\n'
            f'          <p class="kicker">{html.escape(col["cadence"])}</p>\n'
            f'          <h2>{html.escape(col["title"])}</h2>\n'
            f'          <p>{html.escape(col["blurb"])}</p>\n'
            f'          <p class="meta">{html.escape(meta)}</p>\n'
            "        </a>\n"
            "      </li>"
        )

    if all_items:
        latest_cards = "\n".join(render_card(it, show_collection=True) for it in all_items[:12])
        latest_body = '      <ul class="story-list">\n' + latest_cards + "\n      </ul>"
    else:
        latest_body = '      <p class="empty-note">No entries found yet.</p>'

    panels = "\n\n".join(render_collection_panel(col, collected[col["id"]]) for col in COLLECTIONS)
    overview = "\n".join(overview_cards)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Briefs — Japan Tech, Japan Car, Steam Deck, Spies vs Aliens, Adam Curry Brief</title>
  <meta name="description" content="A single home for Japan Tech, Japan Car, Steam Deck &amp; Steam Machine, Spies vs Aliens, and Adam Curry Brief.")>
  <script>
    (function () {{
      try {{
        var t = localStorage.getItem("briefs-hub-theme");
        if (t === "light" || t === "dark") document.documentElement.setAttribute("data-theme", t);
      }} catch (e) {{}}
    }})();
  </script>
  <link rel="stylesheet" href="assets/hub.css">
  <script src="assets/hub.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="masthead">
    <div class="masthead-bar"></div>
    <div class="masthead-inner">
      <p class="site-title"><a href="index.html">Briefs</a></p>
      <div class="masthead-tools">
        <p class="site-tagline">Japan Tech · Japan Car · Steam Deck · Spies vs Aliens · Adam Curry Brief</p>
        <button type="button" class="theme-toggle" id="theme-toggle" aria-label="Switch to dark mode" title="Switch to dark mode">
{THEME_SVG}
        </button>
      </div>
    </div>
  </header>
  <main id="main" class="wrap">
    <div class="page-intro">
      <h1>Briefs</h1>
      <p class="lede">One place to read the Japan Tech and Japan Car weekly roundups and the daily Steam Deck &amp; Steam Machine and Spies vs Aliens briefs, and the Monday and Thursday Adam Curry Brief. Latest entries are listed first; each collection has its own archive.</p>
      <p class="updated">{html.escape(updated_line)}</p>
    </div>

    <ul class="collection-grid">
{overview}
    </ul>

    <div class="tabs" role="tablist" aria-label="Brief collections">
      <button type="button" role="tab" id="tab-latest" data-tab="latest" aria-controls="panel-latest" aria-selected="true">Latest</button>
      <button type="button" role="tab" id="tab-tech" data-tab="tech" aria-controls="panel-tech" aria-selected="false" tabindex="-1">Japan Tech</button>
      <button type="button" role="tab" id="tab-car" data-tab="car" aria-controls="panel-car" aria-selected="false" tabindex="-1">Japan Car</button>
      <button type="button" role="tab" id="tab-steam" data-tab="steam" aria-controls="panel-steam" aria-selected="false" tabindex="-1">Steam Deck</button>
      <button type="button" role="tab" id="tab-spies" data-tab="spies" aria-controls="panel-spies" aria-selected="false" tabindex="-1">Spies vs Aliens</button>
      <button type="button" role="tab" id="tab-adam" data-tab="adam" aria-controls="panel-adam" aria-selected="false" tabindex="-1">Adam Curry</button>
    </div>

    <div role="tabpanel" id="panel-latest" data-tab-panel="latest" aria-labelledby="tab-latest">
      <h2 class="panel-heading">Latest across all briefs</h2>
{latest_body}
    </div>

{panels}
  </main>
  <footer>
    <div class="footer-inner">
      <p>Updated from local Japan Tech, Japan Car, Steam Deck, Spies vs Aliens, and Adam Curry brief folders. Hosted on GitHub Pages.</p>
    </div>
  </footer>
</body>
</html>
"""


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not root.is_dir():
        print(f"build_index.py: not a directory: {root}", file=sys.stderr)
        return 1
    collected: dict[str, list[dict]] = {}
    for col in COLLECTIONS:
        dest = root / col["dir"]
        if not dest.is_dir():
            print(f"build_index.py: missing collection folder: {dest}", file=sys.stderr)
            collected[col["id"]] = []
            continue
        collected[col["id"]] = load_collection(root, col)
        print(f"{col['title']}: {len(collected[col['id']])} entries")
    output = root / "index.html"
    text = render_index(root, collected)
    if not text.endswith("\n"):
        text += "\n"
    output.write_text(text, encoding="utf-8")
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
