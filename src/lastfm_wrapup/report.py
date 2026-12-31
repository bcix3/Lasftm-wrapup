import html
from datetime import datetime, timezone

CSS = """
:root {
  --bg: #0d0d0d; --card: #181818; --border: #2a2a2a;
  --text: #f2f2f2; --muted: #9a9a9a; --accent: #d51007;
  --g1: #d51007; --g2: #ff7a18; --g3: #ff2d78; --g4: #7a5cff;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0; background: var(--bg); color: var(--text);
  font-family: 'Barlow', -apple-system, 'Segoe UI', Roboto, sans-serif;
  line-height: 1.5; overflow-x: hidden;
}
#progress {
  position: fixed; top: 0; left: 0; height: 3px; width: 0; z-index: 99;
  background: linear-gradient(90deg, var(--g1), var(--g2), var(--g3), var(--g4));
}
.wrap { max-width: 920px; margin: 0 auto; padding: 48px 20px 64px; }
.hero { position: relative; overflow: hidden; text-align: center; padding: 40px 0 44px; }
.hero-inner { position: relative; z-index: 1; }
.blob {
  position: absolute; border-radius: 50%; filter: blur(90px);
  opacity: .32; z-index: 0; animation: float 14s ease-in-out infinite;
}
.blob.b1 { background: var(--g1); width: 420px; height: 420px; top: -140px; left: -100px; }
.blob.b2 { background: var(--g4); width: 360px; height: 360px; bottom: -160px; right: -80px; animation-delay: -7s; }
@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(20px, 30px) scale(1.1); }
}
.kicker {
  color: var(--accent); text-transform: uppercase; letter-spacing: .2em;
  font-size: .8rem; font-weight: 700; margin: 0 0 6px;
}
h1 {
  font-size: 3.2rem; margin: .2em 0 .1em; text-transform: uppercase;
  letter-spacing: -.02em; line-height: 1.05;
}
.gradient-text {
  background: linear-gradient(90deg, var(--g2), var(--g3), var(--g4));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.big {
  font-size: 5.2rem; font-weight: 700; margin: 0; line-height: 1.1;
  background: linear-gradient(90deg, var(--g1), var(--g2), var(--g3));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero .muted { font-size: 1.05rem; }
.muted { color: var(--muted); }
.eq { display: flex; gap: 5px; justify-content: center; align-items: flex-end; height: 36px; margin-top: 22px; }
.eq span {
  width: 6px; height: 100%; border-radius: 3px; transform-origin: bottom;
  background: linear-gradient(180deg, var(--g2), var(--g1));
  animation: eq 1.2s ease-in-out infinite;
}
.eq span:nth-child(2) { animation-delay: .2s; }
.eq span:nth-child(3) { animation-delay: .4s; }
.eq span:nth-child(4) { animation-delay: .1s; }
.eq span:nth-child(5) { animation-delay: .3s; }
@keyframes eq { 0%, 100% { transform: scaleY(.25); } 50% { transform: scaleY(1); } }
.card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 14px; padding: 24px; margin: 16px 0;
  transition: transform .3s ease, box-shadow .3s ease;
}
.card:hover { box-shadow: 0 14px 44px rgba(213, 16, 7, .14); }
.card.reveal.visible:hover { transform: translateY(-4px); }
.card h2 { margin: 0 0 16px; font-size: 1.4rem; text-transform: uppercase; letter-spacing: .01em; }
.narrative { font-size: 1.7rem; font-weight: 600; line-height: 1.4; }
.narrative strong {
  background: linear-gradient(90deg, var(--g2), var(--g3));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.narrative .sub {
  display: block; font-size: 1rem; color: var(--muted);
  font-weight: 400; margin-top: 8px;
}
.row {
  margin: 14px 0; transition: opacity .5s ease, transform .5s ease;
  transition-delay: var(--d, 0ms);
}
.row .label { display: flex; justify-content: space-between; gap: 12px; font-size: .95rem; }
.row .name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.row .rank { color: var(--accent); font-weight: 700; margin-right: 10px; }
.row .by { color: var(--muted); }
.row .count { color: var(--muted); white-space: nowrap; }
.track { height: 8px; background: #242424; border-radius: 4px; margin-top: 6px; overflow: hidden; }
.fill {
  height: 100%; width: var(--w); border-radius: 4px;
  background: linear-gradient(90deg, var(--g1), var(--g2));
  transition: width .9s cubic-bezier(.22, 1, .36, 1);
  transition-delay: var(--d, 0ms);
}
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
svg rect.bar {
  fill: var(--accent); transform-box: fill-box; transform-origin: bottom;
  transition: transform .9s cubic-bezier(.22, 1, .36, 1);
  transition-delay: var(--d, 0ms);
}
.js .reveal {
  opacity: 0; transform: translateY(26px);
  transition: opacity .7s ease, transform .7s ease;
  transition-delay: var(--d, 0ms);
}
.js .reveal.visible { opacity: 1; transform: none; }
.js .reveal:not(.visible) .row { opacity: 0; transform: translateY(14px); }
.js .reveal:not(.visible) .fill { width: 0; }
.js .reveal:not(.visible) svg rect.bar { transform: scaleY(0); }
footer { text-align: center; color: var(--muted); font-size: .8rem; margin-top: 40px; }
a { color: var(--accent); }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
  html { scroll-behavior: auto; }
  .js .reveal { opacity: 1; transform: none; }
  .js .reveal:not(.visible) .row { opacity: 1; transform: none; }
  .js .reveal:not(.visible) .fill { width: var(--w); }
  .js .reveal:not(.visible) svg rect.bar { transform: none; }
}
"""

HEAD_SCRIPT = '<script>document.documentElement.classList.add("js");</script>'

BODY_SCRIPT = """
<script>
var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
if (reduced) {
  document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('visible'); });
} else {
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });

  document.querySelectorAll('.countup').forEach(function (el) {
    var target = parseInt(el.getAttribute('data-target'), 10);
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) { return; }
        observer.disconnect();
        var start = null;
        function step(timestamp) {
          if (!start) { start = timestamp; }
          var progress = Math.min((timestamp - start) / 1400, 1);
          var eased = 1 - Math.pow(1 - progress, 3);
          el.textContent = Math.round(target * eased).toLocaleString('en-GB');
          if (progress < 1) { requestAnimationFrame(step); }
        }
        requestAnimationFrame(step);
      });
    }, { threshold: 0.4 });
    observer.observe(el);
  });
}
var bar = document.getElementById('progress');
window.addEventListener('scroll', function () {
  var doc = document.documentElement;
  var max = doc.scrollHeight - doc.clientHeight;
  bar.style.width = (max > 0 ? (doc.scrollTop / max) * 100 : 0) + '%';
}, { passive: true });
</script>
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
            f'<div class="row" style="--d:{index * 70}ms">'
            f'<div class="label"><span class="name"><span class="rank">{index}</span>{name}</span>'
            f'<span class="count">{item["count"]:,}</span></div>'
            f'<div class="track"><div class="fill" style="--w:{pct:.1f}%"></div></div>'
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
                f'<rect class="bar" style="--d:{i * 45}ms" x="{x:.1f}" y="{y:.1f}" '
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


def _section(number, title, body):
    return (
        '<section class="card reveal">'
        f'<p class="kicker">{number:02d}</p>'
        f"<h2>{title}</h2>"
        f"{body}</section>"
    )


def _stat_card(title, value, sub="", delay=0):
    sub_html = f'<p class="muted">{_esc(sub)}</p>' if sub else ""
    return (
        f'<div class="card stat reveal" style="--d:{delay}ms">'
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
        HEAD_SCRIPT,
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600;700&display=swap" rel="stylesheet">',
        f"<style>{CSS}</style>",
        '</head><body><div id="progress"></div><div class="wrap">',
        '<header class="hero reveal">',
        '<div class="blob b1" aria-hidden="true"></div>',
        '<div class="blob b2" aria-hidden="true"></div>',
        '<div class="hero-inner">',
        f'<p class="kicker">{_esc(user)} · last.fm → listenbrainz</p>',
        f'<h1 class="gradient-text">{year} in music</h1>',
    ]
    if not total:
        parts.append(
            '<p class="big">0</p><p class="muted">'
            "No listens found for this year. Check the import and try --refresh.</p>"
        )
    else:
        parts.append(
            f'<p class="big"><span class="countup" data-target="{total}">{total:,}</span></p>'
            '<p class="muted">scrobbles</p>'
            f'<p class="muted">{stats["artists_count"]:,} artists · '
            f'{stats["tracks_count"]:,} tracks · '
            f'listened on {stats["days_listened"]} days</p>'
            '<div class="eq" aria-hidden="true">'
            "<span></span><span></span><span></span><span></span><span></span>"
            "</div>"
        )
    parts.append("</div></header>")

    if total:
        top_artist = stats["top_artists"][0]
        share = round(100 * top_artist["count"] / total, 1)
        parts.append(
            '<section class="card narrative reveal">'
            f'Your top artist was <strong>{_esc(top_artist["name"])}</strong>.'
            f'<span class="sub">{top_artist["count"]:,} plays · '
            f"{share}% of your {year}</span></section>"
        )
        repeat = stats["on_repeat"]
        if repeat:
            parts.append(
                '<section class="card narrative reveal">'
                f'On repeat: <strong>{_esc(repeat["name"])}</strong> '
                f'by {_esc(repeat["artist"])}.'
                f'<span class="sub">{repeat["count"]} plays in one day · '
                f'{_esc(repeat["date"])}</span></section>'
            )

        parts.append(_section(1, "Top artists", _bar_rows(stats["top_artists"])))
        parts.append(_section(2, "Top tracks", _bar_rows(stats["top_tracks"])))
        parts.append(_section(3, "Top albums", _bar_rows(stats["top_albums"])))
        parts.append(_section(
            4, "Month by month", _column_chart(stats["months"], show_values=True)
        ))
        parts.append(_section(
            5,
            f'When you listened <span class="muted">({_esc(tz_name)})</span>',
            _column_chart(stats["hours"]),
        ))

        cards = []
        if stats["busiest_day"]:
            cards.append(_stat_card(
                "Busiest day",
                f'{stats["busiest_day"]["count"]:,} scrobbles',
                stats["busiest_day"]["date"],
                delay=len(cards) * 80,
            ))
        if stats["busiest_month"]:
            cards.append(_stat_card(
                "Busiest month",
                stats["busiest_month"]["label"],
                f'{stats["busiest_month"]["count"]:,} scrobbles',
                delay=len(cards) * 80,
            ))
        if stats["longest_streak"]:
            streak = stats["longest_streak"]
            cards.append(_stat_card(
                "Longest streak",
                f'{streak["days"]} days',
                f'{streak["start"]} → {streak["end"]}',
                delay=len(cards) * 80,
            ))
        if stats["busiest_weekday"]:
            cards.append(_stat_card(
                "Busiest weekday", stats["busiest_weekday"], delay=len(cards) * 80
            ))
        cards.append(_stat_card(
            "One-hit wonders",
            f'{stats["one_hit_wonders"]:,}',
            "tracks you played exactly once",
            delay=len(cards) * 80,
        ))
        cards.append(_stat_card(
            "Daily average",
            f'{stats["avg_per_active_day"]:,}',
            "scrobbles per day you listened",
            delay=len(cards) * 80,
        ))
        if stats["all_year_artists"]:
            cards.append(_stat_card(
                "All-year artists",
                str(len(stats["all_year_artists"])),
                "played in all 12 months: "
                + ", ".join(stats["all_year_artists"]),
                delay=len(cards) * 80,
            ))
        parts.append(f'<div class="grid">{"".join(cards)}</div>')

    parts.append(
        "<footer>"
        f"Generated {generated} · data: ListenBrainz (Last.fm import) · "
        f"times shown in {_esc(tz_name)} · "
        f'{_esc(stats["first_listen"] or "")} – {_esc(stats["last_listen"] or "")}'
        "</footer>"
    )
    parts.append("</div>")
    parts.append(BODY_SCRIPT)
    parts.append("</body></html>")
    return "\n".join(parts)
