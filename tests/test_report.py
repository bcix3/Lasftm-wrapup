import calendar
import re
import shutil
import subprocess
from pathlib import Path
from datetime import datetime, timezone

import pytest

from lastfm_wrapup.facts import compute_facts
from lastfm_wrapup.fetcher import Scrobble
from lastfm_wrapup.report import build_html
from lastfm_wrapup.stats import compute_stats


def ts(y, m, d, h=12):
    return int(datetime(y, m, d, h, tzinfo=timezone.utc).timestamp())


def make_stats(scrobbles):
    return compute_stats(scrobbles, tz_name="UTC", year=2026)


def test_report_contains_key_sections():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 10), "Mudhoney", "Good Enough", "Every Good Boy"),
        Scrobble(ts(2026, 1, 1, 11), "Mudhoney", "Good Enough", "Every Good Boy"),
    ]
    html = build_html(make_stats(scrobbles), user="bcix3", year=2026, tz_name="UTC")

    assert "2026 in music" in html
    assert "artist-spotlight" in html
    assert "Mudhoney" in html
    assert "Top artists" in html
    assert "Top tracks" in html
    assert "Top albums" in html
    assert "Month by month" in html
    assert "When you listened" in html
    assert "<svg" in html
    assert "2 scrobbles" in html
    assert "<script>" in html
    assert "prefers-reduced-motion" in html
    assert 'class="countup"' in html
    assert 'id="progress"' in html
    assert "IntersectionObserver" in html
    assert 'id="story"' in html
    assert "Story mode" in html
    assert 'class="slide g1 active"' in html
    assert "Your top artist" in html
    assert "That's a wrap" in html


def test_report_escapes_user_data():
    scrobbles = [
        Scrobble(ts(2026, 3, 3, 10), '<img src=x onerror=alert(1)>', "T", "Al"),
    ]
    html = build_html(make_stats(scrobbles), user="bcix3", year=2026, tz_name="UTC")

    assert "<img src=x" not in html
    assert "&lt;img src=x" in html


def test_report_handles_empty_stats():
    html = build_html(make_stats([]), user="bcix3", year=2026, tz_name="UTC")

    assert "No listens found" in html


def test_report_includes_artwork_and_dashboard():
    scrobbles = [
        Scrobble(
            ts(2026, 1, 1, 10), "Mudhoney", "Good Enough", "Every Good Boy",
            release_mbid="rel-1",
        ),
        Scrobble(
            ts(2026, 1, 1, 11), "Mudhoney", "Good Enough", "Every Good Boy",
            release_mbid="rel-1",
        ),
    ]
    html = build_html(
        make_stats(scrobbles), user="bcix3", year=2026, tz_name="UTC",
        artist_images={"Mudhoney": "https://img/artist.jpg"},
    )

    assert "https://img/artist.jpg" in html
    assert "https://coverartarchive.org/release/rel-1/front-250" in html
    assert 'class="dash"' in html
    assert 'class="kpis"' in html
    assert "onerror=" in html


def test_story_slides_include_artwork():
    scrobbles = [
        Scrobble(ts(2026, m, 1, 10), "A", "T", "Al", release_mbid="rel-9")
        for m in range(1, 13)
    ] + [
        Scrobble(ts(2026, 1, 1, 11), "A", "T", "Al", release_mbid="rel-9"),
        Scrobble(ts(2026, 1, 1, 12), "A", "T", "Al", release_mbid="rel-9"),
    ]
    html = build_html(
        make_stats(scrobbles), user="bcix3", year=2026, tz_name="UTC",
        artist_images={"A": "https://img/a.jpg"},
    )
    story = html[html.index('id="story"'):]

    assert "https://img/a.jpg" in story
    assert "https://coverartarchive.org/release/rel-9/front-250" in story
    assert "slide-art round" in story
    assert "slide-art square" in story
    assert "slide-avatars" in story


def test_artwork_overrides_win_in_dashboard_and_story():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al", release_mbid="rel-1"),
    ]
    overrides = {
        "track:A::T": "https://img/override.jpg",
        "artist:A": "https://img/artist-override.jpg",
    }
    html = build_html(
        make_stats(scrobbles), user="bcix3", year=2026, tz_name="UTC",
        artist_images={"A": "https://img/a.jpg"}, overrides=overrides,
    )

    assert "https://img/override.jpg" in html
    assert "https://img/artist-override.jpg" in html
    story = html[html.index('id="story"'):]
    assert "https://img/override.jpg" in story
    assert "https://img/artist-override.jpg" in story


def test_report_renders_facts():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 9), "A", "First", "Al"),
        Scrobble(ts(2026, 12, 31, 23), "B", "Last", "Al"),
    ]
    stats = make_stats(scrobbles)
    facts = compute_facts(scrobbles, stats, tz_name="UTC", year=2026)
    html = build_html(stats, user="bcix3", year=2026, tz_name="UTC", facts=facts)

    assert "Random facts" in html
    assert "Year in bookends" in html
    assert "--facts-cols:4" in html


def test_fact_columns_are_symmetric():
    from lastfm_wrapup.report import _fact_columns

    assert _fact_columns(8) == 4
    assert _fact_columns(6) == 3
    assert _fact_columns(4) == 4
    assert _fact_columns(2) == 2
    assert _fact_columns(7) == 4
    assert _fact_columns(5) == 4


def test_top_list_rows_split_ranks_and_scale():
    from lastfm_wrapup.report import _top_list_rows

    items = [
        {"name": f"Track {i}", "artist": "Artist", "count": 100 - i}
        for i in range(1, 11)
    ]
    html = _top_list_rows(items, "track", None, {})

    assert html.count('class="rows-2col"') == 1
    assert html.count('class="row"') == 10
    assert '<span class="rank">1</span>' in html
    assert '<span class="rank">5</span>' in html
    assert '<span class="rank">6</span>' in html
    assert '<span class="rank">10</span>' in html
    assert html.index('rank">6') > html.index('rank">5')
    assert 'title="Track 1 · Artist"' in html


def test_track_and_album_rows_stack_artist_under_title():
    from lastfm_wrapup.report import _bar_rows

    album = _bar_rows([{"name": "The Bad Fire", "artist": "Mogwai", "count": 67}],
                      "album", None, {})
    assert 'class="text two-line"' in album
    assert '<span class="line1">The Bad Fire</span>' in album
    assert '<span class="line2">Mogwai</span>' in album

    track = _bar_rows([{"name": "Wasted Lands", "artist": "Clutch", "count": 36}],
                      "track", None, {})
    assert '<span class="line1">Wasted Lands</span>' in track
    assert '<span class="line2">Clutch</span>' in track

    artist = _bar_rows([{"name": "Mogwai", "count": 150}], "artist", {}, {})
    assert "two-line" not in artist


def test_top_list_rows_small_list_stays_single_column():
    from lastfm_wrapup.report import _top_list_rows

    items = [{"name": "Only", "artist": "A", "count": 3}]
    html = _top_list_rows(items, "track", None, {})

    assert "rows-2col" not in html
    assert '<span class="rank">1</span>' in html


def test_top_artists_use_spotlight_and_portrait_gallery():
    from lastfm_wrapup.report import _artist_gallery

    items = [
        {"name": f"Artist {i}", "count": 101 - i} for i in range(1, 11)
    ]
    images = {item["name"]: f"https://img/artist-{i}.jpg"
              for i, item in enumerate(items, 1)}
    html = _artist_gallery(items, images, {}, total=1000)

    assert html.count('class="artist-spotlight"') == 1
    assert html.count('class="artist-card"') == 9
    assert 'class="artist-showcase"' in html
    assert "No. 1" in html
    assert "10.0% of your year" in html
    assert '<span class="artist-rank">02</span>' in html
    assert '<span class="artist-rank">10</span>' in html
    assert "https://img/artist-1.jpg" in html
    assert "https://img/artist-10.jpg" in html
    assert 'class="row"' not in html
    assert "rows-2col" not in html


def test_artist_gallery_handles_a_single_artist():
    from lastfm_wrapup.report import _artist_gallery

    html = _artist_gallery([{"name": "Only", "count": 1}], {}, {})

    assert 'class="artist-showcase single"' in html
    assert "artist-grid" not in html
    assert "1 play" in html
    assert "1 plays" not in html


def test_report_uses_full_width_top_lists():
    html = build_html(
        make_stats(rich_scrobbles()), user="bcix3", year=2026, tz_name="UTC",
    )

    assert html.count('class="rows-2col"') >= 1
    assert "span-4" not in html
    assert 'class="text two-line"' in html
    artist_section = html.split('<p class="kicker">04</p>', 1)[1].split("</section>", 1)[0]
    assert "artist-showcase" in artist_section
    assert 'class="row"' not in artist_section


def test_month_bars_structure():
    from lastfm_wrapup.report import _month_bars

    months = [
        {"label": calendar.month_abbr[m], "count": m * 10} for m in range(1, 13)
    ]
    svg = _month_bars(months)

    assert svg.count('class="month-track"') == 12
    assert svg.count('class="month-bar"') == 12
    assert svg.count('class="month-label"') == 12
    assert "January · 10 scrobbles" in svg
    assert "December · 120 scrobbles" in svg


def test_month_bars_with_zero_counts():
    from lastfm_wrapup.report import _month_bars

    months = [
        {"label": calendar.month_abbr[m], "count": 0} for m in range(1, 13)
    ]
    svg = _month_bars(months)

    assert svg.count('class="month-track"') == 12
    assert 'class="month-bar"' not in svg


def test_report_uses_vertical_month_chart():
    html = build_html(
        make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")]),
        user="bcix3", year=2026, tz_name="UTC",
    )

    assert 'class="month-bar"' in html
    assert "January · 1 scrobble" in html


def test_clock_chart_structure():
    from lastfm_wrapup.report import _clock_chart

    hours = [{"label": f"{h:02d}", "count": h + 1} for h in range(24)]
    svg = _clock_chart(hours)

    assert svg.count('class="clock-track"') == 24
    assert svg.count('class="clock-seg"') == 24
    assert "PEAK HOUR" in svg
    assert ">23:00</text>" in svg
    assert "15:00 · 16 scrobbles" in svg
    assert svg.count("clock-hour") == 8


def test_clock_chart_with_zero_counts():
    from lastfm_wrapup.report import _clock_chart

    hours = [{"label": f"{h:02d}", "count": 0} for h in range(24)]
    svg = _clock_chart(hours)

    assert svg.count('class="clock-track"') == 24
    assert 'class="clock-seg"' not in svg


def test_report_uses_clock_chart():
    html = build_html(
        make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")]),
        user="bcix3", year=2026, tz_name="UTC",
    )

    assert 'class="clock-track"' in html
    assert "PEAK HOUR" in html
    assert "10:00 · 1 scrobble" in html


def test_heatmap_covers_every_day():
    from lastfm_wrapup.report import _heatmap

    svg = _heatmap({}, 2026)

    assert svg.count("<rect") == 370
    assert "1 Jan 2026 · 0 scrobbles" in svg
    assert "31 Dec 2026 · 0 scrobbles" in svg


def test_heatmap_tooltips_and_levels():
    from lastfm_wrapup.report import _heatmap

    svg = _heatmap({"2026-01-01": 10}, 2026)

    assert "1 Jan 2026 · 10 scrobbles" in svg
    assert 'class="hm l1"' in svg


def test_highlights_row_replaces_repeated_cards():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 10), "Mudhoney", "Good Enough", "Every Good Boy"),
        Scrobble(ts(2026, 1, 1, 11), "Mudhoney", "Good Enough", "Every Good Boy"),
    ]
    html = build_html(make_stats(scrobbles), user="bcix3", year=2026, tz_name="UTC")

    assert 'class="grid highlights"' in html
    assert "<h3>On repeat</h3>" in html
    assert '<p class="stat-value">Good Enough</p>' in html
    assert "Your top artist was" not in html
    assert "<h3>Busiest month</h3>" not in html
    # highlights sit above the charts
    assert html.index("highlights") < html.index("Month by month")


def test_report_includes_heatmap():
    html = build_html(
        make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")]),
        user="bcix3", year=2026, tz_name="UTC",
    )

    assert "Year in listening" in html
    assert "1 Jan 2026 · 1 scrobble" in html


def test_report_renders_personality():
    personality = {
        "label": "The Weekday Explorer",
        "emoji": "☕",
        "description": "Only 19% weekend listening.",
        "schedule": "Weekday Regular",
        "taste": "Explorer",
    }
    html = build_html(
        make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")]),
        user="bcix3", year=2026, tz_name="UTC", personality=personality,
    )

    assert "Your listening personality" in html
    assert "The Weekday Explorer" in html
    assert "Only 19% weekend listening." in html


def test_all_year_card_has_artwork_and_counts():
    scrobbles = [
        Scrobble(ts(2026, month, 1, 12), "A", f"T{month}", "Al")
        for month in range(1, 13)
    ]
    html = build_html(
        make_stats(scrobbles), user="bcix3", year=2026, tz_name="UTC",
        artist_images={"A": "https://img/a.jpg"},
    )

    assert "Played in all 12 months" in html
    assert "ay-artists" in html
    assert "ay-card" in html
    assert "https://img/a.jpg" in html
    assert "12 plays" in html


def rich_scrobbles():
    rows = [
        Scrobble(ts(2026, m, 1, 12), "A", f"T{m}", "Al", release_mbid=f"m{m}")
        for m in range(1, 13)
    ]
    rows.append(Scrobble(ts(2026, 1, 1, 13), "A", "T1", "Al", release_mbid="m1"))
    return rows


def test_story_text_slides_have_content_visuals():
    scrobbles = rich_scrobbles()
    stats = make_stats(scrobbles)
    facts = compute_facts(scrobbles, stats, tz_name="UTC", year=2026)
    html = build_html(stats, user="bcix3", year=2026, tz_name="UTC", facts=facts,
                      artist_images={"A": "https://img/a.jpg"})
    story = html[html.index('id="story"'):]

    for marker in ("slide-collage", "mini-bars", "week-strip", "streak-dots",
                   "slideClockGradient", "slide-list", "slide-covers",
                   "half-bars", "slide-eq"):
        assert marker in story, marker


def test_slide_visual_helpers():
    from lastfm_wrapup.report import (
        _slide_collage, _slide_covers, _slide_half_bars, _slide_top_list,
        _slide_mini_months, _slide_streak, _slide_week,
    )

    months = [{"label": calendar.month_abbr[m], "count": m} for m in range(1, 13)]
    mini = _slide_mini_months(months, "Dec")
    assert mini.count('class="mb') == 12
    assert mini.count("mb hot") == 1

    week = _slide_week({"2026-10-13": 89}, {"iso": "2026-10-13"})
    assert week.count('class="week-day') == 7
    assert "89 plays" in week

    streak = _slide_streak({"days": 53, "start": "9 Nov 2026", "end": "31 Dec 2026"})
    assert streak.count("<rect") == 53

    top = _slide_top_list(
        [{"name": f"T{i}", "artist": "A & B", "count": 10 - i, "release_mbid": ""}
         for i in range(5)], {})
    assert top.count("<li") == 5
    assert "A &amp; B" in top
    assert "10 plays" in top

    halves = _slide_half_bars({"first_half": 100, "second_half": 150})
    assert halves.count("half-row") == 2
    assert "150" in halves

    covers = _slide_covers(
        [{"name": "X", "artist": "A", "mbid": "m1", "label": "Opened"}], {})
    assert "coverartarchive.org/release/m1/front-250" in covers

    collage = _slide_collage(
        [{"name": f"Al{i}", "artist": "A", "release_mbid": f"m{i}"} for i in range(8)],
        {})
    assert collage.count("slide-art square") == 6


def test_slide_durations_adapt_to_text():
    from lastfm_wrapup.report import _slide_duration

    assert _slide_duration({"kicker": "a", "title": "b", "sub": "c"}) == 5000
    assert _slide_duration({"kicker": "", "title": "",
                            "sub": " ".join(["word"] * 10)}) == 6300
    long_slide = {"kicker": "", "title": "", "sub": " ".join(["word"] * 40)}
    assert _slide_duration(long_slide) == 9000


def test_story_timer_markup():
    scrobbles = rich_scrobbles()
    stats = make_stats(scrobbles)
    facts = compute_facts(scrobbles, stats, tz_name="UTC", year=2026)
    html = build_html(stats, user="bcix3", year=2026, tz_name="UTC", facts=facts)
    story = html[html.index('id="story"'):]

    durations = [int(d) for d in re.findall(r'data-duration="(\d+)"', story)]
    assert len(durations) == story.count('<section class="slide ')
    assert all(5000 <= d <= 9000 for d in durations)
    assert story.count('class="seg-fill"') == len(durations)
    assert 'id="story-toggle"' in story
    assert "requestAnimationFrame" in html
    assert "visibilitychange" in html


def test_final_polish_css():
    html = build_html(
        make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")]),
        user="bcix3", year=2026, tz_name="UTC",
    )

    assert "@media print" in html
    assert "tabular-nums" in html
    assert "focus-visible" in html
    assert "body::before" in html
    assert "feTurbulence" in html
    assert "::selection" in html
    assert ".story, .eq, .blob { display: none !important; }" in html


def test_story_timer_autoplays_in_simulated_dom(tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not available for the DOM behavioral test")
    html = build_html(
        make_stats(rich_scrobbles()), user="bcix3", year=2026, tz_name="UTC",
        facts=compute_facts(rich_scrobbles(), make_stats(rich_scrobbles()),
                            tz_name="UTC", year=2026),
    )
    report = tmp_path / "report.html"
    report.write_text(html)
    harness = Path(__file__).parent / "story_dom_test.js"
    result = subprocess.run(
        [node, str(harness), str(report)],
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "PASS" in result.stdout


def test_story_includes_personality_slide_after_intro():
    personality = {
        "label": "The Weekday Explorer",
        "emoji": "☕",
        "description": "Only 19% weekend listening.",
        "schedule": "Weekday Regular",
        "taste": "Explorer",
    }
    html = build_html(
        make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")]),
        user="bcix3", year=2026, tz_name="UTC", personality=personality,
    )
    story = html[html.index('id="story"'):]

    assert "Your listening personality" in story
    assert "The Weekday Explorer" in story
    assert "slide-emoji" in story
    assert story.index("Your listening personality") < story.index("Your top artist")


def test_story_includes_fact_slides_before_wrap():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 9), "A", "First", "Al"),
        Scrobble(ts(2026, 12, 31, 23), "B", "Last", "Al"),
    ]
    stats = make_stats(scrobbles)
    facts = compute_facts(scrobbles, stats, tz_name="UTC", year=2026)
    html = build_html(stats, user="bcix3", year=2026, tz_name="UTC", facts=facts)
    story = html[html.index('id="story"'):]

    assert "Year in bookends" in story
    assert "Second-half surge" in story
    assert "Monthly anthems" in story
    assert story.index("Monthly anthems") < story.index("That's a wrap")


def test_long_streak_dots_stay_inside_viewbox():
    import re
    from lastfm_wrapup.report import _slide_streak

    svg = _slide_streak({"days": 365, "start": "1 Jan 2026", "end": "31 Dec 2026"})
    width, height = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    rects = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg)

    assert len(rects) == 365
    for x, y, w, h in rects:
        assert float(x) + float(w) <= width + 0.2
        assert float(y) + float(h) <= height + 0.2


def test_heatmap_is_wrapped_for_horizontal_scroll():
    html = build_html(
        make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")]),
        user="bcix3", year=2026, tz_name="UTC",
    )
    assert '<div class="hm-scroll"><svg' in html


def test_two_column_lists_can_shrink_below_content_width():
    from lastfm_wrapup.report import CSS

    assert "grid-template-columns: minmax(0, 1fr) minmax(0, 1fr)" in CSS
    assert ".rows-2col { grid-template-columns: minmax(0, 1fr); }" in CSS


def test_story_all_year_slide_caps_at_five_with_more_note():
    from lastfm_wrapup.report import _story_overlay

    stats = make_stats([Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al")])
    names = [f"Artist {i}" for i in range(8)]
    stats["all_year_artists"] = names
    html = _story_overlay(stats, "u", 2026, "UTC")

    assert "Artist 4" in html and "Artist 5" not in html
    assert "played in all 12 months · +3 more" in html


def test_story_replaces_one_hit_slide_with_top_songs():
    scrobbles = rich_scrobbles()
    stats = make_stats(scrobbles)
    html = build_html(stats, user="bcix3", year=2026, tz_name="UTC")
    story = html[html.index('id="story"'):]

    assert "tracks you played exactly once" not in story
    assert "The sound of 2026" in story
    assert story.index("Your top track") < story.index("The sound of 2026")


def test_surge_slide_uses_indigo_theme():
    import re
    scrobbles = rich_scrobbles()
    stats = make_stats(scrobbles)
    facts = compute_facts(scrobbles, stats, tz_name="UTC", year=2026)
    html = build_html(stats, user="bcix3", year=2026, tz_name="UTC", facts=facts)
    story = html[html.index('id="story"'):]
    section = re.search(r'<section class="slide (g\d)[^"]*"[^>]*><div class="content">'
                        r'<div class="half-bars', story)

    assert section and section.group(1) == "g4"


def test_story_tap_zones_never_show_focus_ring():
    from lastfm_wrapup.report import CSS

    html = build_html(make_stats(rich_scrobbles()), user="bcix3", year=2026, tz_name="UTC")
    assert '<button class="nav prev" type="button" tabindex="-1"' in html
    assert '<button class="nav next" type="button" tabindex="-1"' in html
    assert ".nav:focus, .nav:focus-visible { outline: none; }" in CSS


def test_all_year_chips_fill_the_row():
    from lastfm_wrapup.report import CSS

    # auto-fit collapses empty tracks so a few chips stretch across the card
    assert "grid-template-columns: repeat(auto-fit, minmax(210px, 1fr))" in CSS
    assert "auto-fill, minmax(210px" not in CSS
