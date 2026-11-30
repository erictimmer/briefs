# Steam Deck News

A small static site for the daily Steam Deck and Steam Machine gaming brief. There is no database, no build step, and no JavaScript frameworks. Each day is one HTML page; the home page lists them all, grouped by week.

This folder sits next to `JapanTechNews` and `JapanCarNews` in the home directory and follows the same layout, typography, and light/dark theme toggle. Because this brief is daily rather than a weekly set of individual stories, pages live in `days/` instead of `weeks/YYYY-MM-DD/`. Each story in a daily brief still gets a small local thumbnail, and the home-page day card uses the first story’s image, the same way Japan Tech News and Japan Car News show a thumbnail on each card.

## How to open

1. Open the `SteamDeckNews` folder.
2. Double-click `index.html`. It will open in your default browser.
3. You can also open `index.html` with any browser’s File → Open command.

All links between pages are relative, so the site works from a local folder (`file://`) or if you later copy it onto any web server. An internet connection is only needed when you follow a source link in a brief.

## Dark mode

The site follows your system light/dark preference by default. A sun/moon button in the header switches between light and dark and remembers the choice in `localStorage` (key: `steam-deck-news-theme`). A short script in each page’s `<head>` applies the saved theme before the CSS loads, so the page should not flash the wrong colors.

## What’s here

- `index.html` — home page, with a section for each week and a card for each daily brief
- `style.css` — shared stylesheet used by every page (light and dark palettes)
- `script.js` — shared theme-toggle logic
- `days/YYYY-MM-DD.html` — one HTML page per daily brief (the date is the brief’s date in America/Chicago)
- `images/YYYY-MM-DD/` — local story thumbnails (`<slug>.jpg`, or a placeholder `<slug>.svg`). Images are stored in the site, never hotlinked from the original article.

The first brief is the **Nov 28, 2026** sample, in `days/2026-11-28.html`, listed under the week of Nov 23–29, 2026.

## How to add a new daily brief

Do this from the daily routine after the brief’s content is written. Do not invent headlines, details, or source links. Do not modify the sibling `JapanTechNews` or `JapanCarNews` folders.

1. Copy the most recent file in `days/` to a new file named for the brief date:

       days/YYYY-MM-DD.html

   Example: `days/2026-11-29.html`.

2. Edit the new page:

   - Change the `<title>`, the `<h1 class="story-title">`, the `<time datetime="YYYY-MM-DD">` in the byline, and the footer date.
   - Replace the intro (`.summary`) and each `.brief-section` (Hardware, SteamOS / software, Games and deals, or whatever sections the day’s sources actually support). Keep clickable source links in each bullet. Omit a section if that day has no items for it. Do not invent content.
   - Add a small thumbnail for each story (see “Thumbnails for a new day” below). In the brief list, wrap the existing bullet text in `<span class="brief-text">` and put a `<span class="brief-thumb">` with the image before it, pointing at `../images/YYYY-MM-DD/<slug>.jpg` (or `.svg`).
   - If the brief is a regular daily edition rather than a sample, change the “Sample” tag to “Daily brief” (or drop the Sample tag).
   - Keep the theme snippet in `<head>` (the small inline script that reads `steam-deck-news-theme` from `localStorage`).
   - Point the stylesheet and toggle script at `../style.css` and `../script.js`, and the “All briefs” / home links at `../index.html` (those relative paths stay the same).
   - Keep the sun/moon theme toggle button in the header, including `id="theme-toggle"`, so `script.js` can find it.
   - Update the crumb’s week link (`../index.html#week-YYYY-MM-DD`) so it matches the Monday of that week (America/Chicago). Weeks run Monday–Sunday. For example, Nov 30, 2026 is a Monday, so it starts a new section: `week-2026-11-30`, labeled “Week of Nov 30–Dec 6, 2026”.
   - Set Previous / Next links to the neighboring day files in `days/` (`YYYY-MM-DD.html`). On the oldest brief, omit Previous (use `<span class="prev placeholder">` if you want the grid to stay even). On the newest brief, omit Next the same way.

3. Update the previous day’s page so its Next link points at the new file, with the new day’s title in `.nav-title` (for example, “Nov 29, 2026”).

4. Open `index.html` and add a card for the new day. Put the newest day at the top of its week, and put a new week section at the top of the home page when the date is a new Monday.

   - If you need a new week, duplicate an existing `<section class="week-block">…</section>` block. Set the heading (e.g. “Week of Nov 30–Dec 6, 2026”), the section `id` (e.g. `id="week-2026-11-30"`), and the heading `id` (e.g. `id="week-2026-11-30-title"`). You can leave `.week-note` out, or use a short factual line from that week’s briefs — do not invent a recap.
   - Each day card should look like this, with the date, href, tags, title, and teaser updated:

         <li>
           <a class="story-card day-card" href="days/YYYY-MM-DD.html">
             <span class="story-card-media">
               <img src="images/YYYY-MM-DD/<slug>.jpg" alt="Short factual alt text from the lead story" width="480" height="270" loading="lazy">
             </span>
             <span class="story-card-body">
             <div class="story-card-meta">
               <span class="tag">Hardware</span>
               <span class="tag">SteamOS</span>
               <span class="tag">Games and deals</span>
               <time datetime="YYYY-MM-DD">Month D, YYYY</time>
             </div>
             <h3>Steam Deck &amp; Steam Machine Daily Brief: Month D, YYYY</h3>
             <p>Use the brief’s real intro sentence, or a short factual teaser taken from it. Do not invent one.</p>
             </span>
           </a>
         </li>

   - Only include tags for sections that actually appear in that day’s brief.
   - Leave the home page header (theme snippet, `style.css`, `script.js`, and the toggle button) as it is.

5. Open `index.html` in a browser and click through the new day to confirm the back, previous, and next links work, that source links open, that each story thumbnail and the day-card thumbnail appear, and that the theme toggle still works.

Filenames must be `days/YYYY-MM-DD.html`, with no spaces.

## Thumbnails for a new day

Keep every image in that day’s `images/YYYY-MM-DD/` folder. Do not point `<img>` tags at remote URLs.

1. Create `images/YYYY-MM-DD/`.
2. For each story, open the original article and take its `og:image` (or `twitter:image` if there is no `og:image`). Download that file and save a resized copy as `images/YYYY-MM-DD/<slug>.jpg` (or `.webp`). About 480 pixels wide is enough; keep reasonable JPEG/WebP quality. If a bullet cites more than one source, use the first article that has a usable social image.
3. If the article has no usable social image, or the download fails, add a local placeholder instead of a broken image. A simple SVG named `images/YYYY-MM-DD/<slug>.svg` works well: a solid mid-tone rectangle (so it still looks fine in light and dark mode), the section name (Hardware, SteamOS / software, Games and deals, Community, and so on), and a “STEAM DECK NEWS” line.
4. On the day page, use a relative path such as `../images/YYYY-MM-DD/<slug>.jpg`, with `loading="lazy"`, a 16:9 `object-fit: cover` crop (already in `style.css`), and `alt` set to a short factual line from the story. On the home-page day card, use `images/YYYY-MM-DD/<slug>.jpg` for the first story’s image (also `loading="lazy"`).

The daily routine can do this with the helper on the box:

    python3 /workspace/steam-brief/fetch_thumbs.py \
        --site /workspace/steam-deck-news-site \
        --day YYYY-MM-DD \
        --write-html --update-index

That script only uses social-image URLs found on the cited source pages. It never invents image URLs. Run it after the day’s HTML (and its source links) has been written.

## Writing these files from the daily routine

The daily Steam brief routine runs in the cloud on the Grok Bot box, then writes into this folder on Eric’s Mac (`machineId` `29f9830c-6e37-4039-bb0f-1e63ea37393f`, path `/Users/erictimmer/SteamDeckNews`).

1. Build or update `days/YYYY-MM-DD.html` and `index.html` on the box (keep a working copy if useful).
2. Fetch thumbnails: `python3 /workspace/steam-brief/fetch_thumbs.py --site /workspace/steam-deck-news-site --day YYYY-MM-DD --write-html --update-index`.
3. Write the files straight into `/Users/erictimmer/SteamDeckNews/` on the Mac, including the new files under `images/YYYY-MM-DD/`. Prefer `CopyFromBox` with `computer_path` set to the destination file under that folder, or write with a heredoc / Python via machine `Shell`. Do not copy into `/tmp` on the Mac (that path is blocked). Do not touch `JapanTechNews` or `JapanCarNews`.
4. If the Briefs hub is in use, run `/Users/erictimmer/BriefsHub/sync.sh` so the GitHub Pages copy updates too.
5. Verify with machine `Shell`: `ls -la /Users/erictimmer/SteamDeckNews/days/ /Users/erictimmer/SteamDeckNews/images/YYYY-MM-DD/` and `head` the new page and the updated index.
