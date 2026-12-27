# Nintendo Switch News

A small static site for the twice-weekly Nintendo Switch and Switch 2 news brief (Mondays and Thursdays). There is no database and no JavaScript framework. Each edition is one HTML page in `days/`; the home page lists them all, grouped by week (Monday–Sunday).

The layout follows Steam Deck News (`days/YYYY-MM-DD.html` edition pages with Previous / Next, local thumbnails, week sections on the index), restyled to match the Switch look: a Switch-red (#E60012) header with a small Joy-Con mark (neon red #FF3C28 / neon blue #0AB9E6), rounded pill tags and section headings, and white cards on a light-gray background, plus the same light/dark theme toggle as the other briefs.

Live: https://erictimmer.github.io/briefs/switch/

## How to open

Open `index.html` in a browser. All links between pages are relative, so the site works from a local folder or any web server.

## Dark mode

The site follows the system light/dark preference by default. The round sun/moon button in the header switches themes and remembers the choice in `localStorage` (key: `nintendo-switch-news-theme`).

## What's here

- `index.html` — home page, one section per week, one card per edition
- `style.css`, `script.js` — shared styling and theme toggle
- `days/YYYY-MM-DD.html` — one page per edition (edition date in America/Chicago)
- `images/YYYY-MM-DD/` — local story thumbnails (`<slug>.jpg`, or a placeholder `<slug>.svg`). Never hotlinked.
- `README.md` — this file (kept on the box and Drive; not published to GitHub)

The first edition is the **Dec 27, 2026** sample.

## How to add a new edition

Edition content lives as JSON in `/workspace/switch-brief/editions/YYYY-MM-DD.json`, and the pages are generated from it. Do not invent headlines, dates, summaries or URLs; open every source link and confirm it loads and check its date.

1. Research Switch / Switch 2 news since the previous edition (see `/workspace/switch-brief/RUNBOOK.md` for sources). Check `/workspace/brief-inbox/switch/*.md` so stories already used are not repeated.
2. Write `/workspace/switch-brief/editions/YYYY-MM-DD.json`:

       {
         "date": "YYYY-MM-DD",
         "label": "Monday edition",        // or "Thursday edition"
         "intro": "2–3 sentence summary of the edition",
         "stories": [
           {"section": "Nintendo news", "headline": "English headline", "date": "YYYY-MM-DD",
            "source": "Nintendo Life", "url": "https://...",
            "extra": [["Nintendo", "https://..."]],
            "summary": "2–4 sentences from facts read in the article"}
         ]
       }

   Sections, in display order: `Nintendo news`, `Games & releases`, `System updates`, `Reviews`, `Deals`, `Hardware`. Empty sections are left out. `extra` is optional (additional source links). The story's primary link must be the first link in its list item, with `href` as the first attribute (the generator does this).
   **Top Stories:** add a `"top_stories"` list to the edition JSON with the 3-5 biggest stories, in order: `[{"url": "https://...", "line": "one-line summary"}, ...]`. The URLs must match story `url`s in the same edition. The build puts a Top Stories section of larger feature cards at the top of the edition page and, for the latest edition, on the home page. Without the list, stories marked `"top": true` are used, and if none are marked the builder picks 4 automatically. See `/workspace/switch-brief/RUNBOOK.md`.
3. Build the pages (this also writes placeholder thumbnails and fixes Previous/Next links on neighbouring editions):

       python3 /workspace/switch-brief/build_site.py

4. Fetch real thumbnails from each story's source page (og:image / twitter:image, resized to about 480px):

       python3 /workspace/switch-brief/fetch_thumbs.py --site /workspace/switch-news-site --day YYYY-MM-DD --manifest /workspace/switch-brief/thumb-manifest-YYYY-MM-DD.json

   Then rebuild so the pages pick up the downloaded images, and delete leftover placeholder SVGs that have a matching .jpg:

       python3 /workspace/switch-brief/build_site.py
       cd /workspace/switch-news-site/images/YYYY-MM-DD && for f in *.svg; do [ -f "${f%.svg}.jpg" ] && rm "$f"; done

   If a story has no usable social image, its placeholder SVG (Switch-colored, with the section name) stays.
5. Save the edition's stories to `/workspace/brief-inbox/switch/YYYY-MM-DD.md` (one line each: headline, date, one-line summary, source, URL).
6. Check every internal link and image path resolves, and that every source link returns HTTP 200.
7. Publish to Drive and GitHub as described in `/workspace/switch-brief/RUNBOOK.md`.
