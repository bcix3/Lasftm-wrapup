from datetime import datetime, timezone

from lastfm_wrapup.facts import compute_facts, compute_personality
from lastfm_wrapup.fetcher import Scrobble
from lastfm_wrapup.stats import compute_stats


def ts(y, m, d, h=12):
    return int(datetime(y, m, d, h, tzinfo=timezone.utc).timestamp())


def make(scrobbles):
    stats = compute_stats(scrobbles, tz_name="UTC", year=2026)
    return compute_facts(scrobbles, stats, tz_name="UTC", year=2026)


def by_label(facts, label):
    return next(f for f in facts if f["label"] == label)


def test_empty_input():
    assert compute_facts([], compute_stats([], year=2026), year=2026) == []


def test_bookends_and_one_hit_share():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 9), "A", "First", "Al"),
        Scrobble(ts(2026, 12, 31, 23), "B", "Last", "Al"),
    ]
    facts = make(scrobbles)

    bookends = by_label(facts, "Year in bookends")
    assert "First" in bookends["text"]
    assert "Last" in bookends["sub"]
    assert "First" in bookends["story"]["title"]
    assert "Last" in bookends["story"]["sub"]
    assert bookends["story"]["covers"][0]["name"] == "First"
    assert bookends["story"]["covers"][1]["name"] == "Last"
    assert by_label(facts, "One-hit wonders")["text"].startswith("100%")


def test_weekend_and_after_hours_split():
    scrobbles = [
        Scrobble(ts(2026, 1, 3, 23), "A", "T", "Al"),
        Scrobble(ts(2026, 1, 5, 12), "A", "T2", "Al"),
    ]
    facts = make(scrobbles)

    assert by_label(facts, "Weekend vs weekday")["text"].startswith("50%")
    assert by_label(facts, "After hours")["text"].startswith("50%")


def test_longest_silence():
    scrobbles = [
        Scrobble(ts(2026, 1, 1, 12), "A", "T", "Al"),
        Scrobble(ts(2026, 1, 10, 12), "A", "T", "Al"),
    ]
    facts = make(scrobbles)

    assert by_label(facts, "Longest silence")["text"].startswith("8 days")


def test_second_half_surge_and_late_discoveries():
    scrobbles = [Scrobble(ts(2026, 1, 15, 12), "A", "T", "Al")] + [
        Scrobble(ts(2026, 11, day, 12), "B", f"T{day}", "Al")
        for day in range(1, 4)
    ]
    facts = make(scrobbles)

    surge = by_label(facts, "Second-half surge")
    assert "200% more" in surge["text"]
    assert surge["story"]["big"] == "+200%"
    assert surge["story"]["title"] == "more listening in Jul–Dec"
    assert surge["story"]["first_half"] == 1
    assert surge["story"]["second_half"] == 3
    assert by_label(facts, "Late-year discoveries")["text"].startswith(
        "1 artist made"
    )


def test_monthly_anthems():
    scrobbles = [
        Scrobble(ts(2026, 1, 10, 12), "A", "JanSong", "Al"),
        Scrobble(ts(2026, 1, 11, 12), "A", "JanSong", "Al"),
        Scrobble(ts(2026, 12, 10, 12), "B", "DecSong", "Al"),
    ]
    facts = make(scrobbles)

    anthems = by_label(facts, "Monthly anthems")
    assert "JanSong" in anthems["text"]
    assert "DecSong" in anthems["sub"]
    assert "JanSong" in anthems["story"]["title"]
    assert "DecSong" in anthems["story"]["sub"]
    assert anthems["story"]["covers"][0]["label"] == "January anthem"
    assert anthems["story"]["covers"][1]["label"] == "December anthem"


def test_small_percentages_show_less_than_one():
    base = ts(2026, 1, 1, 12)
    scrobbles = [
        Scrobble(base + i * 86400, "A", f"T{i}", "Al") for i in range(200)
    ]
    scrobbles.append(Scrobble(base + 200 * 86400 + 11 * 3600, "A", "Late", "Al"))
    facts = make(scrobbles)

    assert by_label(facts, "After hours")["text"].startswith("<1%")


def weekday_scrobbles(hour=12, track_prefix="T"):
    rows = []
    for week in range(4):
        for weekday in range(5):
            day = 5 + week * 7 + weekday
            for n in range(2):
                rows.append(
                    Scrobble(ts(2026, 1, day, hour + n), "A",
                             f"{track_prefix}{week}{weekday}{n}", "Al")
                )
    return rows


def personality_for(scrobbles):
    stats = compute_stats(scrobbles, tz_name="UTC", year=2026)
    return compute_personality(scrobbles, stats, tz_name="UTC", year=2026)


def test_personality_weekday_explorer():
    personality = personality_for(weekday_scrobbles())

    assert personality["label"] == "The Weekday Explorer"
    assert personality["emoji"] == "☕"
    assert "busiest day Monday" in personality["description"]
    assert "one-hit wonders" in personality["description"]


def test_personality_night_owl():
    personality = personality_for(weekday_scrobbles(hour=22))

    assert personality["label"].startswith("The Night")
    assert personality["schedule"] == "Night Owl"


def test_personality_weekend_warrior():
    scrobbles = [
        Scrobble(ts(2026, 1, day, 12), "A", f"T{day}", "Al")
        for day in (3, 4, 10, 11, 17, 18)
    ]
    personality = personality_for(scrobbles)

    assert personality["label"].startswith("The Weekend")
    assert personality["schedule"] == "Weekend Warrior"


def test_personality_loyalist():
    scrobbles = [
        Scrobble(ts(2026, 1, 5 + i, 12), "A", "T", "Al") for i in range(5)
    ]
    personality = personality_for(scrobbles)

    assert personality["taste"] == "Loyalist"
    assert personality["label"] == "The Weekday Loyalist"


def test_personality_empty():
    assert compute_personality([], compute_stats([], year=2026), year=2026) is None


def test_facts_ignore_listens_outside_local_year():
    scrobbles = [
        Scrobble(ts(2026, 8, 1), "A", "x"),
        Scrobble(ts(2026, 12, 31, 20), "B", "y"),  # 1 Jan 2027 in Tokyo
    ]
    stats = compute_stats(scrobbles, tz_name="Asia/Tokyo", year=2026)
    facts = compute_facts(scrobbles, stats, tz_name="Asia/Tokyo", year=2026)

    assert by_label(facts, "Year in bookends")["sub"].startswith("Closed with “x”")
    assert "Second-half surge" not in [f["label"] for f in facts]


def test_late_discoveries_uses_report_year():
    scrobbles = [Scrobble(ts(2025, 11, 1), "A", "x")]
    stats = compute_stats(scrobbles, tz_name="UTC", year=2025)
    facts = compute_facts(scrobbles, stats, tz_name="UTC", year=2025)

    fact = by_label(facts, "Late-year discoveries")
    assert "first 2025 appearance" in fact["text"]
    assert "2026" not in fact["text"] + fact["sub"]


def test_second_half_slowdown_wording():
    scrobbles = [
        Scrobble(ts(2026, 2, d, 12), "A", f"T{d}", "Al") for d in range(1, 5)
    ] + [Scrobble(ts(2026, 9, 1, 12), "B", "X", "Al")]
    fact = by_label(make(scrobbles), "Second-half slowdown")

    assert fact["story"]["big"] == "−75%"
    assert fact["story"]["title"] == "less listening in Jul–Dec"
