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
it, and the last slide exits back to the full report.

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
.venv/bin/python -m lastfm_wrapup --user YOUR_LISTENBRAINZ_USER --year 2026 --tz Europe/London
```

Options:

| Option | Default | Meaning |
| --- | --- | --- |
| `--user` | `bcix3` | ListenBrainz username to fetch |
| `--year` | `2026` | Calendar year to report on |
| `--tz` | `UTC` | IANA timezone for the listening clock and daily stats |
| `--out` | `report.html` | Output HTML file |
| `--cache` | `data/listens-<year>.json` | Local cache of fetched scrobbles |
| `--refresh` | off | Re-fetch even if the cache exists |
| `--delay` | `1.0` | Seconds between API pages (be polite) |

The fetched scrobbles are cached in `data/` so repeated runs are instant and
you don't hammer the API. `data/` is gitignored because it holds your raw
listening history; `report.html` contains aggregated stats only and is
committed to share the report.

## Development

```bash
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest
```

## Project layout

- `src/lastfm_wrapup/fetcher.py` — ListenBrainz API client (backwards
  pagination over a bounded time range, deduplication, JSON cache)
- `src/lastfm_wrapup/stats.py` — all report statistics
- `src/lastfm_wrapup/report.py` — self-contained HTML/SVG generator
- `src/lastfm_wrapup/__main__.py` — CLI entry point
- `tests/` — pytest suite (synthetic data, no network)
