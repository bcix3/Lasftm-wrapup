import html
from datetime import datetime, timezone

CSS = """
:root {
  --bg: #0d0d0d; --card: #181818; --border: #2a2a2a;
  --text: #f2f2f2; --muted: #9a9a9a; --accent: #d51007;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--bg); color: var(--text);
  font-family: 'Barlow', -apple-system, 'Segoe UI', Roboto, sans-serif;
  line-height: 1.5;
}
.wrap { max-width: 920px; margin: 0 auto; padding: 48px 20px 64px; }
.hero { text-align: center; padding: 24px 0 36px; }
.kicker {
  color: var(--accent); text-transform: uppercase; letter-spacing: .2em;
  font-size: .8rem; font-weight: 700; margin: 0;
}
h1 { font-size: 3rem; margin: .2em 0 .1em; }
.big { font-size: 5rem; font-weight: 700; margin: 0; color: var(--accent); line-height: 1.1; }
.hero .muted { font-size: 1.05rem; }
.muted { color: var(--muted); }
.card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 14px; padding: 24px; margin: 16px 0;
}
.card h2 { margin: 0 0 16px; font-size: 1.25rem; }
.narrative { font-size: 1.6rem; font-weight: 600; line-height: 1.4; }
.narrative .sub {
  display: block; font-size: 1rem; color: var(--muted);
  font-weight: 400; margin-top: 8px;
}
.row { margin: 14px 0; }
.row .label { display: flex; justify-content: space-between; gap: 12px; font-size: .95rem; }
.row .name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.row .rank { color: var(--accent); font-weight: 700; margin-right: 10px; }
.row .by { color: var(--muted); }
.row .count { color: var(--muted); white-space: nowrap; }
.track { height: 8px; background: #242424; border-radius: 4px; margin-top: 6px; overflow: hidden; }
.fill { height: 100%; background: var(--accent); border-radius: 4px; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; }
.grid .card { margin: 0; }
.stat h3 {
  margin: 0 0 8px; font-size: .78rem; text-transform: uppercase;
  letter-spacing: .12em; color: var(--muted);
}
.stat-value { font-size: 1.5rem; font-weight: 700; margin: 0; }
.stat .muted { font-size: .85rem; margin: 6px 0 0; }
svg { width: 100%; height: auto; display: block; }
svg text { fill: var(--muted); font-size: 11px; font-family: inherit; }
svg text.val { fill: var(--text); font-size: 11px; }
svg rect.bar { fill: var(--accent); }
footer { text-align: center; color: var(--muted); font-size: .8rem; margin-top: 40px; }
a { color: var(--accent); }
"""


def _esc(value):
    return html.escape(str(value))


def _bar_rows(items):
    if not items:
        return '<p class="muted">No data.</p>'
    top = items[0]["count"] or 1
    rows = []
    for index, item in enumerate(items, 1):
        name = _esc(item["name"])
        if item.get("artist"):
            name += f' <span class="by">· {_esc(item["artist"])}</span>'
        pct = item["count"] / top * 100
        rows.append(
            '<div class="row">'
            f'<div class="label"><span class="name"><span class="rank">{index}</span>{name}</span>'
            f'<span class="count">{item["count"]:,}</span></div>'
            f'<div class="track"><div class="fill" style="width:{pct:.1f}%"></div></div>'
            "</div>"
        )
    return "".join(rows)


def _column_chart(points, show_values=False, height=200, width=880):
    top = max((p["count"] for p in points), default=0) or 1
    slot = width / len(points)
    bar_w = slot * 0.68
    parts = [
        f'<svg viewBox="0 0 {width} {height + 34}" role="img" '
        'preserveAspectRatio="xMidYMid meet">'
    ]
    for i, point in enumerate(points):
        value = point["count"]
        center = i * slot + slot / 2
        if value:
            h = value / top * height
            x = i * slot + (slot - bar_w) / 2
            y = height - h
            parts.append(
                f'<rect class="bar" x="{x:.1f}" y="{y:.1f}" '
                f'width="{bar_w:.1f}" height="{h:.1f}" rx="3"/>'
            )
            if show_values:
                parts.append(
                    f'<text class="val" x="{center:.1f}" y="{y - 6:.1f}" '
                    f'text-anchor="middle">{value:,}</text>'
                )
        parts.append(
            f'<text x="{center:.1f}" y="{height + 20}" '
            f'text-anchor="middle">{_esc(point["label"])}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def _stat_card(title, value, sub=""):
    sub_html = f'<p class="muted">{_esc(sub)}</p>' if sub else ""
    return (
        '<div class="card stat">'
        f"<h3>{_esc(title)}</h3>"
        f'<p class="stat-value">{_esc(value)}</p>'
        f"{sub_html}</div>"
    )


def build_html(stats, user, year, tz_name):
    total = stats["total"]
    generated = datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en"><head>',
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{_esc(user)} · {year} in music</title>",
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600;700&display=swap" rel="stylesheet">',
        f"<style>{CSS}</style>",
        "</head><body><div class=\"wrap\">",
        '<header class="hero">',
        f'<p class="kicker">{_esc(user)} · last.fm → listenbrainz</p>',
        f"<h1>{year} in music</h1>",
    ]
    if not total:
        parts.append(
            '<p class="big">0</p><p class="muted">'
            "No listens found for this year. Check the import and try --refresh.</p>"
        )
    else:
        parts.append(
            f'<p class="big">{total:,}</p>'
            '<p class="muted">scrobbles</p>'
            f'<p class="muted">{stats["artists_count"]:,} artists · '
            f'{stats["tracks_count"]:,} tracks · '
            f'listened on {stats["days_listened"]} days</p>'
        )
    parts.append("</header>")

    if total:
        top_artist = stats["top_artists"][0]
        share = round(100 * top_artist["count"] / total, 1)
        parts.append(
            '<section class="card narrative">'
            f'Your top artist was <strong>{_esc(top_artist["name"])}</strong>.'
            f'<span class="sub">{top_artist["count"]:,} plays · '
            f"{share}% of your {year}</span></section>"
        )
        repeat = stats["on_repeat"]
        if repeat:
            parts.append(
                '<section class="card narrative">'
                f'On repeat: <strong>{_esc(repeat["name"])}</strong> '
                f'by {_esc(repeat["artist"])}.'
                f'<span class="sub">{repeat["count"]} plays in one day · '
                f'{_esc(repeat["date"])}</span></section>'
            )

        parts.append(
            '<section class="card"><h2>Top artists</h2>'
            f'{_bar_rows(stats["top_artists"])}</section>'
        )
        parts.append(
            '<section class="card"><h2>Top tracks</h2>'
            f'{_bar_rows(stats["top_tracks"])}</section>'
        )
        parts.append(
            '<section class="card"><h2>Top albums</h2>'
            f'{_bar_rows(stats["top_albums"])}</section>'
        )
        parts.append(
            '<section class="card"><h2>Month by month</h2>'
            f'{_column_chart(stats["months"], show_values=True)}</section>'
        )
        parts.append(
            '<section class="card">'
            f"<h2>When you listened <span class=\"muted\">({_esc(tz_name)})</span></h2>"
            f'{_column_chart(stats["hours"])}</section>'
        )

        cards = []
        if stats["busiest_day"]:
            cards.append(_stat_card(
                "Busiest day",
                f'{stats["busiest_day"]["count"]:,} scrobbles',
                stats["busiest_day"]["date"],
            ))
        if stats["busiest_month"]:
            cards.append(_stat_card(
                "Busiest month",
                stats["busiest_month"]["label"],
                f'{stats["busiest_month"]["count"]:,} scrobbles',
            ))
        if stats["longest_streak"]:
            streak = stats["longest_streak"]
            cards.append(_stat_card(
                "Longest streak",
                f'{streak["days"]} days',
                f'{streak["start"]} → {streak["end"]}',
            ))
        if stats["busiest_weekday"]:
            cards.append(_stat_card("Busiest weekday", stats["busiest_weekday"]))
        cards.append(_stat_card(
            "One-hit wonders",
            f'{stats["one_hit_wonders"]:,}',
            "tracks you played exactly once",
        ))
        cards.append(_stat_card(
            "Daily average",
            f'{stats["avg_per_active_day"]:,}',
            "scrobbles per day you listened",
        ))
        if stats["all_year_artists"]:
            cards.append(_stat_card(
                "All-year artists",
                str(len(stats["all_year_artists"])),
                "played in all 12 months: "
                + ", ".join(stats["all_year_artists"]),
            ))
        parts.append(f'<div class="grid">{"".join(cards)}</div>')

    parts.append(
        "<footer>"
        f"Generated {generated} · data: ListenBrainz (Last.fm import) · "
        f"times shown in {_esc(tz_name)} · "
        f'{_esc(stats["first_listen"] or "")} – {_esc(stats["last_listen"] or "")}'
        "</footer>"
    )
    parts.append("</div></body></html>")
    return "\n".join(parts)
