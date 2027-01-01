# Lasftm-wrapup

A Spotify-Wrapped-style year-in-music report for your **Last.fm** listening
history, generated as a single self-contained HTML page. Dark Last.fm look
with animated Wrapped-style presentation: gradient hero with equalizer,
count-up totals, scroll-triggered reveals, staggered bars and growing charts,
and a scroll progress bar. All animation is CSS + vanilla JS inline in the
file, works offline, and respects `prefers-reduced-motion`.

A **story mode** button (in the hero, plus a floating ▶ button) opens a
full-screen Wrapped-style slide deck: one stat per slide, per-slide gradient
backgrounds, segmented progress bar, and staggered text animations. Navigate
with tap zones, arrow keys / space, or touch swipe; Esc or the × button closes
it, and the last slide exits back to the full report. The top artist, top
track, top album and on-repeat slides show large artwork (round artist photo,
square cover), and the all-year artists slide shows an overlapping avatar row
— same sources and placeholder fallbacks as the dashboard. The deck also
ends with three fact slides (year in bookends, second-half surge, monthly
anthems) just before the closing slide. Slide 2 is your listening
personality: big emoji, label and description. Every slide carries a
content-linked visual rather than plain text: a cover collage (intro), mini
month chart with the biggest month highlighted, a week strip around the
busiest day, streak dots, the radial clock, a top-5 songs list, dual
covers for bookends and anthems, half-year comparison bars for the surge,
and an equalizer on the closing slide.

Story mode **auto-advances** like Spotify/Instagram stories: each slide gets
5–9 seconds based on how much text it carries (content-heavy slides linger
longer), the top segments fill as time elapses, and the deck stops on the
last slide. A ❚❚/▶ button pauses and resumes, manual navigation resets the
timer, switching tabs pauses playback, and `prefers-reduced-motion` users
get manual-only mode by default.

The main page is a responsive **dashboard**: KPI tiles up top, a personality
banner, a highlights row (on repeat, busiest day, longest streak, busiest
weekday), monthly bars beside a **24-hour radial listening clock** (one segment
per hour, arc length proportional to scrobbles, peak hour in the centre,
hover tooltips), a year heatmap, and full-width top sections. Top artists
uses a No. 1 portrait spotlight beside a three-by-three gallery for ranks
2–10, while tracks and albums use two-column ranked lists (ranks 1–5 left,
6–10 right, square covers and hover tooltips for full names) — collapsing
to a single column on narrow screens. Track and album rows stack the title
on the first line and the artist on a smaller muted second line; names too
long for the row are truncated with an ellipsis (full name on hover).

A **Random facts** section computes Spotify-style observations from your
history: year bookends (first/last track of the year), weekend and
after-hours listening splits, second-half vs first-half change, longest
silence between scrobbles, January vs December anthems, late-year
discoveries, and one-hit-wonder share.

More dashboard features:

- **Year in listening** — a GitHub-style heatmap of all 365 days, shaded by
  scrobble count (quantile-based red scale), with per-day hover tooltips,
  month labels and a Less/More legend. On phones it scrolls sideways
  instead of shrinking.
- **All-year artists card** — a full-width card listing everyone you played
  in all 12 months, with round artist photos and play counts (story mode
  shows the top five plus a "+N more" note).
- **Listening personality** — a Wrapped-style label computed from your
  metrics: a schedule dimension (Night Owl / Weekend Warrior / Weekday
  Regular / Everyday Listener / Flexible Listener) combined with a taste
  dimension (Explorer / Loyalist / All-Rounder), plus a description using
  your real numbers.

Final polish on top of the dashboard: a fixed vignette and faint grain
overlay with elevated cards, tabular numerals for aligned counts, keyboard
focus rings, a red selection colour, and a **print stylesheet** — File →
Print → Save as PDF produces a clean light copy with story controls and
animations hidden.

## Artwork

- **Album/track covers** come from the [Cover Art Archive](https://coverartarchive.org/),
  using the release MBIDs already present in your ListenBrainz data — no extra
  lookups needed.
- **Artist photos** come from Deezer's open search API (no key required) and
  are cached in `data/artwork-cache.json`.
- Images are hotlinked with lazy loading and letter-placeholder fallbacks if a
  URL fails. Use `--no-images` to skip the artist photo lookup entirely.
- **Manual overrides**: `artwork-overrides.json` (repo root, tracked) maps keys
  to image URLs — `artist:Name`, `album:Artist::Album`, `track:Artist::Track`.
  Overrides win over Deezer and Cover Art Archive in both the dashboard and
  story mode; the included Clutch entry is an example. Point `--overrides` at
  a different file if you keep several.

## Where the data comes from

Last.fm now requires a paid Pro subscription for API read access, so this
project reads your history from **ListenBrainz** instead. Import your Last.fm
history once at [listenbrainz.org/import-data](https://listenbrainz.org/import-data/)
(the Importers section), then this tool fetches it through ListenBrainz's free
open API — no API keys, no tokens, no paid tier. Reading public listens
requires no authentication.

## Requirements

- Python 3.11+ (uses `zoneinfo` for timezones)
- One runtime dependency: `requests` (installed automatically)

## Usage

```bash
python -m venv .venv
.venv/bin/pip install -e .
.venv/bin/python -m lastfm_wrapup --user YOUR_LISTENBRAINZ_USER --year 2026 --tz Europe/Dublin
```

Options:

| Option | Default | Meaning |
| --- | --- | --- |
| `--user` | `bcix3` | ListenBrainz username to fetch |
| `--year` | `2026` | Calendar year to report on |
| `--tz` | `UTC` | IANA timezone for the listening clock and daily stats |
| `--out` | `report.html` | Output HTML file |
| `--cache` | `data/listens-<user>-<year>.json` | Local cache of fetched scrobbles |
| `--refresh` | off | Re-fetch even if the cache exists |
| `--delay` | `1.0` | Seconds between API pages (be polite) |
| `--no-images` | off | Skip the artist photo lookup |
| `--overrides` | `artwork-overrides.json` | JSON file of manual artwork URL overrides |

The fetched scrobbles are cached in `data/` so repeated runs are instant and
you don't hammer the API. `data/` is gitignored because it holds your raw
listening history; `report.html` contains aggregated stats only and is
committed to share the report.

## Development

```bash
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest
```

The suite includes a behavioral test (`tests/story_dom_test.js`) that executes
the real story scripts in a simulated DOM via Node and verifies autoplay,
auto-advance, pause/resume, last-slide stop and reopen behavior. It runs
automatically within pytest when Node is available (otherwise skipped), and
can also be run directly: `node tests/story_dom_test.js report.html`.

## Project layout

- `src/lastfm_wrapup/fetcher.py` — ListenBrainz API client (backwards
  pagination over a bounded time range, deduplication, JSON cache)
- `src/lastfm_wrapup/artwork.py` — Cover Art Archive URLs and Deezer artist
  photo lookup with caching
- `src/lastfm_wrapup/facts.py` — Spotify-style random facts computed from
  the scrobbles
- `src/lastfm_wrapup/stats.py` — all report statistics
- `src/lastfm_wrapup/report.py` — self-contained HTML/SVG generator
- `src/lastfm_wrapup/__main__.py` — CLI entry point
- `tests/` — pytest suite (synthetic data, no network)
