# Briefs

A consolidated GitHub Pages site for three local brief collections:

- **Japan Tech** (weekly) from `/Users/erictimmer/JapanTechNews`
- **Japan Car** (weekly) from `/Users/erictimmer/JapanCarNews`
- **Steam Deck & Steam Machine** (daily) from `/Users/erictimmer/SteamDeckNews`

Live site: [https://erictimmer.github.io/briefs/](https://erictimmer.github.io/briefs/)

Repository: [https://github.com/erictimmer/briefs](https://github.com/erictimmer/briefs)

The working copy of the site lives in this folder: `/Users/erictimmer/BriefsHub`.

## What is in this folder

- `index.html` — hub home page, generated from the copied collection folders
- `assets/hub.css` and `assets/hub.js` — hub styles and theme/tab behavior
- `tech/`, `car/`, `steam/` — copies of the three brief sites, so every existing page and its relative CSS/JS links still work
- `build_index.py` — reads those copies and regenerates `index.html`
- `sync.sh` — copies the source folders, rebuilds the hub, and publishes only when something changed

The hub page is built from what is actually in the folders. It does not hardcode a list of stories that would go stale.

## How to refresh the site

From a terminal on this Mac:

```bash
/Users/erictimmer/BriefsHub/sync.sh
```

The script:

1. Copies the three source folders into `tech/`, `car/`, and `steam/` (it never writes back into the source folders).
2. Regenerates `index.html` from those copies.
3. Commits and pushes to GitHub only if the published files actually changed.
4. Does nothing harmful if you run it twice in a row with no new briefs — the second run prints “No changes to publish.” and exits.

GitHub Pages is served from the `main` branch root. A push usually appears on the live site within a minute or two.

The daily Steam Deck brief routine can call `sync.sh` after it updates `/Users/erictimmer/SteamDeckNews`. Do not add a launchd or cron job here unless you decide you want one later.

## Source folders

`sync.sh` only reads these paths. It does not modify `JapanTechNews` or `JapanCarNews`.

| Collection | Cadence | Source on this Mac | Copy in the repo |
| --- | --- | --- | --- |
| Japan Tech | Weekly | `/Users/erictimmer/JapanTechNews` | `tech/` |
| Japan Car | Weekly | `/Users/erictimmer/JapanCarNews` | `car/` |
| Steam Deck & Steam Machine | Daily | `/Users/erictimmer/SteamDeckNews` | `steam/` |

If a source folder is missing, the script stops with an error and does not push a partial update.
