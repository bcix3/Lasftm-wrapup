import calendar
from datetime import datetime
from zoneinfo import ZoneInfo

from .stats import in_local_year


def _date_label(dt):
    return f"{dt.day} {calendar.month_abbr[dt.month]} {dt.year}"


def _pct(part, whole):
    value = 100 * part / whole
    if 0 < value < 1:
        return "<1"
    return str(round(value))


def compute_facts(scrobbles, stats, tz_name="UTC", year=2026):
    tz = ZoneInfo(tz_name)
    scrobbles = in_local_year(scrobbles, tz_name, year)
    rows = sorted(
        ((s, datetime.fromtimestamp(s.listened_at, tz)) for s in scrobbles),
        key=lambda row: row[0].listened_at,
    )
    total = len(rows)
    if not total:
        return []
    facts = []

    first, first_dt = rows[0]
    last, last_dt = rows[-1]
    facts.append({
        "label": "Year in bookends",
        "text": f"Opened with “{first.track}” by {first.artist}",
        "sub": f"Closed with “{last.track}” by {last.artist} on {_date_label(last_dt)}",
        "story": {
            "kicker": "Year in bookends",
            "title": f"“{first.track}”",
            "big": "",
            "sub": f"opening track by {first.artist} · you closed with "
                   f"“{last.track}” by {last.artist}",
            "covers": [
                {"name": first.track, "artist": first.artist,
                 "mbid": first.release_mbid,
                 "label": f"Opened · {_date_label(first_dt)}"},
                {"name": last.track, "artist": last.artist,
                 "mbid": last.release_mbid,
                 "label": f"Closed · {_date_label(last_dt)}"},
            ],
        },
    })

    weekend = sum(1 for _, dt in rows if dt.weekday() >= 5)
    facts.append({
        "label": "Weekend vs weekday",
        "text": f"{_pct(weekend, total)}% of your scrobbles landed on a weekend",
        "sub": f"{weekend:,} of {total:,} · busiest weekday: "
               f"{stats['busiest_weekday'] or 'n/a'}",
    })

    late = sum(1 for _, dt in rows if dt.hour >= 22 or dt.hour < 4)
    peak = max(stats["hours"], key=lambda h: h["count"])
    facts.append({
        "label": "After hours",
        "text": f"{_pct(late, total)}% of your listening happened between 10pm and 4am",
        "sub": f"{late:,} late-night scrobbles · peak hour {peak['label']}:00",
    })

    first_half = sum(1 for _, dt in rows if dt.month <= 6)
    second_half = total - first_half
    if first_half:
        change = round(100 * (second_half - first_half) / first_half)
        direction = "more" if change >= 0 else "less"
        kicker = "Second-half surge" if change >= 0 else "Second-half slowdown"
        sign = "+" if change >= 0 else "−"
        facts.append({
            "label": kicker,
            "text": f"{abs(change)}% {direction} listening in Jul–Dec than Jan–Jun",
            "sub": f"{first_half:,} vs {second_half:,} scrobbles",
            "story": {
                "kicker": kicker,
                "title": f"{direction} listening in Jul–Dec",
                "big": f"{sign}{abs(change)}%",
                "sub": f"{second_half:,} scrobbles vs {first_half:,} "
                       f"in Jan–Jun",
                "first_half": first_half,
                "second_half": second_half,
            },
        })

    days = sorted({dt.date() for _, dt in rows})
    longest = (0, None, None)
    for a, b in zip(days, days[1:]):
        silent = (b - a).days - 1
        if silent > longest[0]:
            longest = (silent, a, b)
    if longest[0] > 0:
        silent, a, b = longest
        facts.append({
            "label": "Longest silence",
            "text": f"{silent} days without a single scrobble",
            "sub": f"{_date_label(datetime(a.year, a.month, a.day))} → "
                   f"{_date_label(datetime(b.year, b.month, b.day))}",
        })

    monthly = {}
    monthly_mbid = {}
    for s, dt in rows:
        key = (dt.month, s.artist, s.track)
        monthly[key] = monthly.get(key, 0) + 1
        if s.release_mbid:
            monthly_mbid.setdefault(key, s.release_mbid)
    anthems = {}
    for (month, artist, track), count in monthly.items():
        if month not in anthems or count > anthems[month][2]:
            anthems[month] = (artist, track, count,
                              monthly_mbid.get((month, artist, track), ""))
    if 1 in anthems and 12 in anthems:
        jan = anthems[1]
        dec = anthems[12]
        facts.append({
            "label": "Monthly anthems",
            "text": f"January sounded like “{jan[1]}” by {jan[0]}",
            "sub": f"December sounded like “{dec[1]}” by {dec[0]} · {dec[2]} plays",
            "story": {
                "kicker": "Monthly anthems",
                "title": f"“{jan[1]}”",
                "big": "",
                "sub": f"January · by {jan[0]} — December: “{dec[1]}” "
                       f"by {dec[0]} ({dec[2]} plays)",
                "covers": [
                    {"name": jan[1], "artist": jan[0], "mbid": jan[3],
                     "label": "January anthem"},
                    {"name": dec[1], "artist": dec[0], "mbid": dec[3],
                     "label": "December anthem"},
                ],
            },
        })

    first_month = {}
    for s, dt in rows:
        first_month.setdefault(s.artist, dt.month)
    late_artists = sum(1 for month in first_month.values() if month >= 10)
    plural = "" if late_artists == 1 else "s"
    facts.append({
        "label": "Late-year discoveries",
        "text": f"{late_artists} artist{plural} made their first {year} appearance in Oct–Dec",
        "sub": f"based on first play within {year}",
    })

    distinct = stats["tracks_count"]
    if distinct:
        one_hits = stats["one_hit_wonders"]
        facts.append({
            "label": "One-hit wonders",
            "text": f"{_pct(one_hits, distinct)}% of your tracks got exactly one spin",
            "sub": f"{one_hits:,} of {distinct:,} distinct tracks",
        })

    return facts


def compute_personality(scrobbles, stats, tz_name="UTC", year=2026):
    tz = ZoneInfo(tz_name)
    scrobbles = in_local_year(scrobbles, tz_name, year)
    rows = [(s, datetime.fromtimestamp(s.listened_at, tz)) for s in scrobbles]
    total = len(rows)
    if not total:
        return None

    weekend = round(100 * sum(1 for _, dt in rows if dt.weekday() >= 5) / total)
    late = round(100 * sum(1 for _, dt in rows if dt.hour >= 22 or dt.hour < 4) / total)
    days = stats["days_listened"]
    year_days = 366 if calendar.isleap(year) else 365
    distinct = stats["tracks_count"]
    one_hit = round(100 * stats["one_hit_wonders"] / distinct) if distinct else 0
    top_share = round(100 * stats["top_artists"][0]["count"] / total, 1)
    first_month = {}
    for s, dt in rows:
        first_month.setdefault(s.artist, dt.month)
    late_artists = sum(1 for month in first_month.values() if month >= 10)

    if late >= 10:
        schedule, emoji, word = "Night Owl", "🦉", "Night"
        schedule_blurb = f"{late}% of your listening happened after 10pm."
    elif weekend >= 35:
        schedule, emoji, word = "Weekend Warrior", "⚔️", "Weekend"
        schedule_blurb = f"{weekend}% of your scrobbles landed on weekends."
    elif days >= 0.9 * year_days:
        schedule, emoji, word = "Everyday Listener", "📅", "Everyday"
        schedule_blurb = f"You listened on {days} of {year_days} days."
    elif weekend < 30:
        schedule, emoji, word = "Weekday Regular", "☕", "Weekday"
        schedule_blurb = (f"Only {weekend}% weekend listening · busiest day "
                          f"{stats['busiest_weekday'] or 'n/a'}.")
    else:
        schedule, emoji, word = "Flexible Listener", "🎛️", "Flexible"
        schedule_blurb = f"A mix of weekdays and weekends ({weekend}% weekend)."

    if top_share >= 8 and one_hit < 60:
        taste = "Loyalist"
        taste_blurb = f"Your top artist alone made up {top_share}% of your year."
    elif one_hit >= 50:
        taste = "Explorer"
        taste_blurb = (f"{one_hit}% of your tracks were one-hit wonders and "
                       f"{late_artists} artists debuted in Oct–Dec.")
    else:
        taste = "All-Rounder"
        taste_blurb = f"A balanced mix of repeats and new finds ({one_hit}% one-hit tracks)."

    return {
        "label": f"The {word} {taste}",
        "schedule": schedule,
        "taste": taste,
        "emoji": emoji,
        "description": f"{schedule_blurb} {taste_blurb}",
    }
