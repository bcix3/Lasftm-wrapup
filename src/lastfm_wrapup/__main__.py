import argparse
from datetime import datetime, timezone
from pathlib import Path

from .artwork import fetch_artist_images, load_overrides
from .facts import compute_facts, compute_personality
from .fetcher import fetch_listens, load_cache, save_cache
from .report import build_html
from .stats import compute_stats


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="lastfm_wrapup",
        description=(
            "Generate a Wrapped-style HTML report from ListenBrainz "
            "listens (imported from Last.fm)."
        ),
    )
    parser.add_argument("--user", default="bcix3", help="ListenBrainz username")
    parser.add_argument("--year", type=int, default=2026, help="calendar year")
    parser.add_argument("--tz", default="UTC", help="IANA timezone, e.g. Europe/London")
    parser.add_argument("--out", default="report.html", help="output HTML file")
    parser.add_argument("--cache", default=None, help="cache file path")
    parser.add_argument("--refresh", action="store_true", help="re-fetch even if cached")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between API pages")
    parser.add_argument(
        "--no-images", action="store_true", help="skip artist image lookup"
    )
    parser.add_argument(
        "--overrides",
        default="artwork-overrides.json",
        help="JSON file of artwork URL overrides",
    )
    args = parser.parse_args(argv)

    # Fetch the UTC year padded by a day on each side so the cache covers the
    # local year in any timezone (UTC-12..UTC+14); stats filter to --tz's year.
    pad = 24 * 3600
    start = int(datetime(args.year, 1, 1, tzinfo=timezone.utc).timestamp()) - pad
    end = int(datetime(args.year + 1, 1, 1, tzinfo=timezone.utc).timestamp()) - 1 + pad
    cache = Path(args.cache or f"data/listens-{args.user}-{args.year}.json")

    if cache.exists() and not args.refresh:
        scrobbles = load_cache(cache)
        print(f"Loaded {len(scrobbles):,} scrobbles from {cache}")
    else:
        print(f"Fetching {args.year} listens for {args.user} from ListenBrainz…")
        scrobbles = fetch_listens(args.user, start, end, delay=args.delay)
        save_cache(cache, scrobbles)
        print(f"Fetched {len(scrobbles):,} scrobbles → {cache}")

    stats = compute_stats(scrobbles, tz_name=args.tz, year=args.year)
    facts = compute_facts(scrobbles, stats, tz_name=args.tz, year=args.year)
    personality = compute_personality(scrobbles, stats, tz_name=args.tz, year=args.year)

    artist_images = {}
    if stats["total"] and not args.no_images:
        names = [a["name"] for a in stats["top_artists"]]
        for name in stats["all_year_artists"] or []:
            if name not in names:
                names.append(name)
        artist_images = fetch_artist_images(
            names, cache_path="data/artwork-cache.json"
        )
        found = sum(1 for url in artist_images.values() if url)
        print(f"Artist images: {found}/{len(names)} found")

    overrides = load_overrides(args.overrides)
    html = build_html(
        stats,
        user=args.user,
        year=args.year,
        tz_name=args.tz,
        artist_images=artist_images,
        overrides=overrides,
        facts=facts,
        personality=personality,
    )
    Path(args.out).write_text(html)
    print(f"Wrote {args.out}")

    if stats["total"]:
        top_artist = stats["top_artists"][0]
        top_track = stats["top_tracks"][0]
        print(f"Top artist: {top_artist['name']} ({top_artist['count']:,} plays)")
        print(
            f"Top track: {top_track['name']} by {top_track['artist']} "
            f"({top_track['count']:,} plays)"
        )
        if stats["busiest_month"]:
            print(
                f"Busiest month: {stats['busiest_month']['label']} "
                f"({stats['busiest_month']['count']:,})"
            )


if __name__ == "__main__":
    main()
