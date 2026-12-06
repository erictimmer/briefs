# Japan Car News

A small static site for weekly Japan-origin car news roundups. There is no database, no build step, and no JavaScript frameworks. Each week is a folder of HTML pages; the home page lists them all.

## How to open

1. Unzip `japan-car-news-site.zip` if you received the archive, or open the `japan-car-news-site` folder.
2. Double-click `index.html`. It will open in your default browser.
3. You can also open `index.html` with any browser’s File → Open command.

All links between pages are relative, so the site works from a local folder (`file://`) or if you later copy it onto any web server. An internet connection is only needed when you follow a link to the original Japanese article.

## Dark mode

The site follows your system light/dark preference by default. A sun/moon button in the header switches between light and dark and remembers the choice in `localStorage` (key: `japan-car-news-theme`). A short script in each page’s `<head>` applies the saved theme before the CSS loads, so the page should not flash the wrong colors.

## What’s here

- `index.html` — home page, with a section for each week
- `style.css` — shared stylesheet used by every page (light and dark palettes)
- `script.js` — shared theme-toggle logic
- `weeks/YYYY-MM-DD/` — one folder per week (the date is the week’s start). Each story is a separate HTML file in that folder.
- `weeks/YYYY-MM-DD/img/` — local story thumbnails (`<slug>.jpg` or a placeholder `<slug>.svg`). Images are stored in the site, never hotlinked from the original article.

The first week is **November 17–24, 2026**, in `weeks/2026-11-17/`.

The latest week is **November 30–December 6, 2026**, in `weeks/2026-11-30/`.

## How to add a new week

1. Create a new folder named for the Monday (or start date) of the week, for example:

       weeks/2026-11-24/

2. Copy an existing story page from `weeks/2026-11-17/` into the new folder and edit it:

   - Change the headline, source, date (omit the date if it isn’t known), summary, and the original-article URL.
   - Keep the summary limited to facts from that week’s roundup; don’t invent details.
   - Keep the theme snippet in `<head>` (the small inline script that reads `japan-car-news-theme` from `localStorage`).
   - Point the stylesheet and toggle script at `../../style.css` and `../../script.js`, and the “All stories” / home links at `../../index.html` (those relative paths stay the same).
   - Keep the sun/moon theme toggle button in the header, including `id="theme-toggle"`, so `script.js` can find it.
   - Set Previous / Next links to the other story files **in the same folder** (`filename.html`). On the first story, leave Previous empty or omit it; on the last story, omit Next.
   - Add a thumbnail (see below) and point the story-page `<img>` at `img/<slug>.jpg` (or `.svg`).

3. Open `index.html` and duplicate the existing `<section class="week-block">…</section>` block. Update:

   - The heading (e.g. “Week of Nov 24–30, 2026”)
   - The `id` on the section (e.g. `id="week-2026-11-24"`)
   - Each story card’s `href` so it points at the new folder, for example `weeks/2026-11-24/your-slug.html`
   - Each card’s thumbnail `src` so it points at `weeks/2026-11-24/img/<slug>.jpg` (or `.svg`)
   - Titles, sources, teasers, alt text (use the English headline), and topic groups as needed

   Put the newest week at the top of the home page. Leave the home page header (theme snippet, `style.css`, `script.js`, and the toggle button) as it is.

4. Open `index.html` in a browser and click through the new week to confirm the back, previous, and next links work, that the theme toggle still works on the new pages, and that each thumbnail appears on the card and the story page.

Story filenames should be short English slugs, such as `honda-avancier.html`, with no spaces.

## Thumbnails for a new week

Keep every image in the week’s `img/` folder. Do not point `<img>` tags at remote URLs.

1. Create `weeks/YYYY-MM-DD/img/`.
2. For each story, open the original article and take its `og:image` (or `twitter:image` if there is no `og:image`). Download that file and save a resized copy as `weeks/YYYY-MM-DD/img/<slug>.jpg` (or `.webp`). About 480 pixels wide is enough; keep reasonable JPEG/WebP quality.
3. If the article has no usable social image, or the download fails, add a local placeholder instead of a broken image. A simple SVG named `img/<slug>.svg` works well: a solid colored rectangle, the topic name (New models, EVs & powertrains, Industry & business, Tech & autonomy, Motorsport & culture, and so on), and a “Japan Car News” line. Pick a mid-tone background so the placeholder still looks fine in both light and dark mode. A starter template:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 270" width="480" height="270" role="img" aria-label="New models">
  <rect width="480" height="270" fill="#3d3a2e"/>
  <circle cx="430" cy="-10" r="150" fill="#4d493b"/>
  <circle cx="-20" cy="300" r="120" fill="#2e2c24"/>
  <rect x="32" y="36" width="36" height="36" rx="6" fill="none" stroke="#e8e0c8" stroke-width="2"/>
  <text x="32" y="200" fill="#f4efe3" font-family="Georgia, 'Palatino Linotype', 'Times New Roman', serif" font-size="28">New models</text>
  <text x="32" y="228" fill="#cfc6a8" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif" font-size="11" letter-spacing="2.2">JAPAN CAR NEWS</text>
</svg>
```

4. On the home-page card, use a relative path such as `weeks/2026-11-24/img/<slug>.jpg`, with `loading="lazy"`, a fixed aspect ratio (`object-fit: cover` is already in `style.css`), and `alt` set to the English headline. On the story page, use `img/<slug>.jpg` for the larger image at the top (no lazy loading needed).
