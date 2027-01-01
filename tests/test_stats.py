from datetime import datetime, timezone

from lastfm_wrapup.fetcher import Scrobble
from lastfm_wrapup.stats import compute_stats


def ts(y, m, d, h=12):
    return int(datetime(y, m, d, h, tzinfo=timezone.utc).timestamp())


def sample():
    return [
        Scrobble(ts(2026, 1, 1, 10), "Mudhoney", "Good Enough", "Every Good Boy"),
        Scrobble(ts(2026, 1, 1, 11), "Mudhoney", "Good Enough", "Every Good Boy"),
        Scrobble(ts(2026, 1, 2, 11), "Mudhoney", "Let It Slide", "Every Good Boy"),
        Scrobble(ts(2026, 2, 1, 23), "LaFaro", "Mr Heskey", "LaFaro"),
        Scrobble(ts(2026, 2, 2, 1), "LaFaro", "Girl Is a Drummer", "LaFaro"),
    ]


def test_totals_and_top_lists():
    stats = compute_stats(sample(), tz_name="UTC", year=2026)

    assert stats["total"] == 5
    assert stats["artists_count"] == 2
    assert stats["tracks_count"] == 4
    assert stats["top_artists"][0] == {"name": "Mudhoney", "count": 3}
    assert stats["top_tracks"][0]["name"] == "Good Enough"
    assert stats["top_tracks"][0]["count"] == 2
    assert stats["top_albums"][0]["name"] == "Every Good Boy"
    assert stats["top_albums"][0]["count"] == 3


def test_monthly_and_hourly_buckets():
    stats = compute_stats(sample(), tz_name="UTC", year=2026)

    january = stats["months"][0]
    february = stats["months"][1]
    assert (january["label"], january["count"]) == ("Jan", 3)
    assert (february["label"], february["count"]) == ("Feb", 2)
    assert sum(m["count"] for m in stats["months"]) == 5
    assert stats["hours"][10]["count"] == 1
    assert stats["hours"][11]["count"] == 2
    assert stats["hours"][23]["count"] == 1
    assert stats["hours"][1]["count"] == 1


def test_busiest_day_streak_and_repeat():
    stats = compute_stats(sample(), tz_name="UTC", year=2026)

    assert stats["busiest_day"] == {"date": "1 Jan 2026", "count": 2, "iso": "2026-01-01"}
    assert stats["busiest_month"] == {"label": "January", "count": 3}
    assert stats["longest_streak"]["days"] == 2
    assert stats["on_repeat"] == {
        "name": "Good Enough",
        "artist": "Mudhoney",
        "date": "1 Jan 2026",
        "count": 2,
        "release_mbid": "",
    }
    assert stats["one_hit_wonders"] == 3
    assert stats["days_listened"] == 4


def test_timezone_shifts_hours_and_dates():
    stats = compute_stats(sample(), tz_name="America/New_York", year=2026)

    assert stats["hours"][18]["count"] == 1
    assert stats["hours"][20]["count"] == 1
    assert stats["busiest_day"] == {"date": "1 Jan 2026", "count": 2, "iso": "2026-01-01"}


def test_empty_input():
    stats = compute_stats([], tz_name="UTC", year=2026)

    assert stats["total"] == 0
    assert stats["top_artists"] == []
    assert stats["busiest_day"] is None
    assert stats["on_repeat"] is None


def test_top_lists_include_representative_release_mbid():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 10), "A", "T", "Al", release_mbid="m1"),
        Scrobble(ts(2026, 1, 2, 10), "A", "T", "Al", release_mbid="m1"),
        Scrobble(ts(2026, 1, 3, 10), "A", "T", "Al", release_mbid="m2"),
    ]
    stats = compute_stats(scrobbles, tz_name="UTC", year=2026)

    assert stats["top_tracks"][0]["release_mbid"] == "m1"
    assert stats["top_albums"][0]["release_mbid"] == "m1"


def test_all_year_artist_details():
    scrobbles = [
        Scrobble(ts(2026, month, 1, 12), "A", f"T{month}", "Al")
        for month in range(1, 13)
    ]
    stats = compute_stats(scrobbles, tz_name="UTC", year=2026)

    assert stats["all_year_artists"] == ["A"]
    assert stats["all_year_artist_details"] == [{"name": "A", "count": 12}]


def test_daily_counts_exported():
    stats = compute_stats(sample(), tz_name="UTC", year=2026)

    assert stats["daily"]["2026-01-01"] == 2
    assert stats["daily"]["2026-01-02"] == 1
    assert stats["daily"]["2026-02-02"] == 1
    assert "2026-01-03" not in stats["daily"]


def test_on_repeat_includes_release_mbid():
    scrobbles = [
        Scrobble(ts(2026, 3, 3, 10), "A", "T", "Al", release_mbid="m9"),
        Scrobble(ts(2026, 3, 3, 11), "A", "T", "Al", release_mbid="m9"),
        Scrobble(ts(2026, 3, 4, 11), "A", "T", "Al", release_mbid="m9"),
    ]
    stats = compute_stats(scrobbles, tz_name="UTC", year=2026)

    assert stats["on_repeat"]["release_mbid"] == "m9"


def test_only_local_year_is_counted():
    # 20:00 UTC on 31 Dec 2026 is already 1 Jan 2027 in Tokyo.
    scrobbles = [
        Scrobble(ts(2026, 6, 1), "A", "x"),
        Scrobble(ts(2026, 12, 31, 20), "B", "y"),
    ]
    stats = compute_stats(scrobbles, tz_name="Asia/Tokyo", year=2026)

    assert stats["total"] == 1
    assert stats["last_listen"] == "1 Jun 2026"
    assert "2027-01-01" not in stats["daily"]


def test_previous_year_local_listens_excluded():
    # 02:00 UTC on 1 Jan 2026 is still 31 Dec 2025 in New York.
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 2), "A", "x"),
        Scrobble(ts(2026, 3, 1), "B", "y"),
    ]
    stats = compute_stats(scrobbles, tz_name="America/New_York", year=2026)

    assert stats["total"] == 1
    assert stats["months"][11]["count"] == 0


def test_all_year_artists_not_capped():
    scrobbles = [
        Scrobble(ts(2026, m, 1), f"Artist {a}", "T")
        for m in range(1, 13) for a in range(7)
    ]
    stats = compute_stats(scrobbles, tz_name="UTC", year=2026)

    assert len(stats["all_year_artists"]) == 7
    assert len(stats["all_year_artist_details"]) == 7
