import calendar
from datetime import datetime
from zoneinfo import ZoneInfo


def _date_label(dt):
    return f"{dt.day} {calendar.month_abbr[dt.month]} {dt.year}"


def _pct(part, whole):
    value = 100 * part / whole
    if 0 < value < 1:
        return "<1"
    return str(round(value))


def compute_facts(scrobbles, stats, tz_name="UTC", year=2026):
    tz = ZoneInfo(tz_name)
    rows = sorted(
        ((s, datetime.fromtimestamp(s.listened_at, tz)) for s in scrobbles),
        key=lambda row: row[0].listened_at,
    )
    total = len(rows)
    if not total:
        return []
    facts = []

    first, _ = rows[0]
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
        facts.append({
            "label": "Second-half surge",
            "text": f"{abs(change)}% {direction} listening in Jul–Dec than Jan–Jun",
            "sub": f"{first_half:,} vs {second_half:,} scrobbles",
            "story": {
                "kicker": "Second-half surge",
                "title": f"{direction} listening",
                "big": f"{abs(change)}%",
                "sub": f"Jul–Dec vs Jan–Jun · {second_half:,} vs "
                       f"{first_half:,} scrobbles",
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
    for s, dt in rows:
        key = (dt.month, s.artist, s.track)
        monthly[key] = monthly.get(key, 0) + 1
    anthems = {}
    for (month, artist, track), count in monthly.items():
        if month not in anthems or count > anthems[month][2]:
            anthems[month] = (artist, track, count)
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
            },
        })

    first_month = {}
    for s, dt in rows:
        first_month.setdefault(s.artist, dt.month)
    late_artists = sum(1 for month in first_month.values() if month >= 10)
    plural = "" if late_artists == 1 else "s"
    facts.append({
        "label": "Late-year discoveries",
        "text": f"{late_artists} artist{plural} made their first 2026 appearance in Oct–Dec",
        "sub": "based on first play within your imported history",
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
