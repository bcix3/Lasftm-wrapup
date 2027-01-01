import calendar
from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo


def _date_label(dt):
    return f"{dt.day} {calendar.month_abbr[dt.month]} {dt.year}"


def in_local_year(scrobbles, tz_name, year):
    """Keep only scrobbles whose local date (in tz_name) falls in year."""
    tz = ZoneInfo(tz_name)
    return [
        s for s in scrobbles
        if datetime.fromtimestamp(s.listened_at, tz).year == year
    ]


def compute_stats(scrobbles, tz_name="UTC", year=2026, top_n=10):
    tz = ZoneInfo(tz_name)
    scrobbles = in_local_year(scrobbles, tz_name, year)
    local = [datetime.fromtimestamp(s.listened_at, tz) for s in scrobbles]
    total = len(scrobbles)

    artists = Counter(s.artist for s in scrobbles)
    tracks = Counter((s.artist, s.track) for s in scrobbles)
    albums = Counter(
        (s.artist, s.album) for s in scrobbles if s.album
    )

    track_releases = defaultdict(Counter)
    album_releases = defaultdict(Counter)
    for s in scrobbles:
        if not s.release_mbid:
            continue
        track_releases[(s.artist, s.track)][s.release_mbid] += 1
        if s.album:
            album_releases[(s.artist, s.album)][s.release_mbid] += 1

    def representative(releases):
        return releases.most_common(1)[0][0] if releases else ""

    monthly = Counter((dt.year, dt.month) for dt in local)
    hourly = Counter(dt.hour for dt in local)
    daily = Counter(dt.date() for dt in local)
    weekday = Counter(dt.weekday() for dt in local)

    months_covered = sorted(
        {dt.month for dt in local if dt.year == year}
    )
    months = [
        {
            "label": calendar.month_abbr[m],
            "count": monthly.get((year, m), 0),
        }
        for m in range(1, 13)
    ]
    hours = [
        {"label": f"{h:02d}", "count": hourly.get(h, 0)} for h in range(24)
    ]

    busiest_day = None
    if daily:
        day, count = daily.most_common(1)[0]
        busiest_day = {"date": _date_label(datetime(day.year, day.month, day.day)), "count": count, "iso": day.isoformat()}

    busiest_month = None
    year_months = [m for m in months if m["count"] > 0]
    if year_months:
        top = max(year_months, key=lambda m: m["count"])
        busiest_month = {
            "label": calendar.month_name[months.index(top) + 1],
            "count": top["count"],
        }

    longest_streak = None
    days = sorted(daily)
    if days:
        best = current = 1
        best_start = best_end = current_start = days[0]
        for previous, day in zip(days, days[1:]):
            if (day - previous).days == 1:
                current += 1
            else:
                current = 1
                current_start = day
            if current > best:
                best = current
                best_start = current_start
                best_end = day
        longest_streak = {
            "days": best,
            "start": _date_label(datetime(best_start.year, best_start.month, best_start.day)),
            "end": _date_label(datetime(best_end.year, best_end.month, best_end.day)),
        }

    on_repeat = None
    if scrobbles:
        per_day_track = Counter(
            (dt.date(), s.artist, s.track) for s, dt in zip(scrobbles, local)
        )
        (day, artist, track), count = per_day_track.most_common(1)[0]
        if count > 1:
            on_repeat = {
                "name": track,
                "artist": artist,
                "date": _date_label(datetime(day.year, day.month, day.day)),
                "count": count,
                "release_mbid": representative(track_releases[(artist, track)]),
            }

    months_by_artist = defaultdict(set)
    for s, dt in zip(scrobbles, local):
        if dt.year == year:
            months_by_artist[s.artist].add(dt.month)
    all_year_artists = None
    if len(months_covered) == 12:
        loyal = [a for a, m in months_by_artist.items() if len(m) == 12]
        loyal.sort(key=lambda a: artists[a], reverse=True)
        all_year_artists = loyal

    busiest_weekday = None
    if weekday:
        index, _ = weekday.most_common(1)[0]
        busiest_weekday = calendar.day_name[index]

    first_dt = local[0] if local else None
    last_dt = local[-1] if local else None

    return {
        "total": total,
        "artists_count": len(artists),
        "tracks_count": len(tracks),
        "albums_count": len(albums),
        "days_listened": len(daily),
        "avg_per_active_day": round(total / len(daily), 1) if daily else 0,
        "top_artists": [
            {"name": name, "count": count}
            for name, count in artists.most_common(top_n)
        ],
        "top_tracks": [
            {
                "name": track,
                "artist": artist,
                "count": count,
                "release_mbid": representative(track_releases[(artist, track)]),
            }
            for (artist, track), count in tracks.most_common(top_n)
        ],
        "top_albums": [
            {
                "name": album,
                "artist": artist,
                "count": count,
                "release_mbid": representative(album_releases[(artist, album)]),
            }
            for (artist, album), count in albums.most_common(top_n)
        ],
        "months": months,
        "hours": hours,
        "daily": {day.isoformat(): count for day, count in daily.items()},
        "busiest_day": busiest_day,
        "busiest_month": busiest_month,
        "busiest_weekday": busiest_weekday,
        "longest_streak": longest_streak,
        "on_repeat": on_repeat,
        "one_hit_wonders": sum(1 for c in tracks.values() if c == 1),
        "all_year_artists": all_year_artists,
        "all_year_artist_details": [
            {"name": name, "count": artists[name]}
            for name in (all_year_artists or [])
        ],
        "first_listen": _date_label(first_dt) if first_dt else None,
        "last_listen": _date_label(last_dt) if last_dt else None,
    }
