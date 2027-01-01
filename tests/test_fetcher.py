from lastfm_wrapup.fetcher import fetch_listens


def make_listen(ts, artist="A", track="T", album="Al"):
    return {
        "listened_at": ts,
        "track_metadata": {
            "artist_name": artist,
            "track_name": track,
            "release_name": album,
        },
    }


def test_pages_backwards_and_dedupes():
    pages = {
        1000: [make_listen(100), make_listen(90)],
        90: [make_listen(90), make_listen(80)],
        80: [make_listen(80), make_listen(70)],
    }
    calls = []

    def transport(url, params):
        calls.append(params["max_ts"])
        return {"payload": {"listens": pages[params["max_ts"]]}}

    result = fetch_listens("u", start_ts=75, end_ts=1000, delay=0, transport=transport)

    assert [s.listened_at for s in result] == [80, 90, 100]
    assert calls == [1000, 90, 80]


def test_empty_response():
    def transport(url, params):
        return {"payload": {"listens": []}}

    assert fetch_listens("u", 0, 100, delay=0, transport=transport) == []


def test_stops_at_earliest_listen_without_looping():
    pages = {
        200: [make_listen(150), make_listen(100)],
        100: [make_listen(100)],
    }

    def transport(url, params):
        return {"payload": {"listens": pages[params["max_ts"]]}}

    result = fetch_listens("u", start_ts=50, end_ts=200, delay=0, transport=transport)

    assert [s.listened_at for s in result] == [100, 150]


def test_missing_album_becomes_empty_string():
    def transport(url, params):
        return {
            "payload": {
                "listens": [
                    {
                        "listened_at": 10,
                        "track_metadata": {
                            "artist_name": "A",
                            "track_name": "T",
                        },
                    }
                ]
            }
        }

    result = fetch_listens("u", 0, 10, delay=0, transport=transport)

    assert result[0].album == ""


def test_release_mbid_prefers_caa_then_release_then_lastfm():
    def transport_for(meta):
        def transport(url, params):
            return {
                "payload": {
                    "listens": [{"listened_at": 10, "track_metadata": meta}]
                }
            }

        return transport

    base = {"artist_name": "A", "track_name": "T", "release_name": "Al"}
    result = fetch_listens("u", 0, 10, delay=0, transport=transport_for(
        {**base, "mbid_mapping": {"caa_release_mbid": "caa", "release_mbid": "rel"}}
    ))
    assert result[0].release_mbid == "caa"
    result = fetch_listens("u", 0, 10, delay=0, transport=transport_for(
        {**base, "mbid_mapping": {"release_mbid": "rel"}}
    ))
    assert result[0].release_mbid == "rel"
    result = fetch_listens("u", 0, 10, delay=0, transport=transport_for(
        {**base, "additional_info": {"lastfm_release_mbid": "lfm"}}
    ))
    assert result[0].release_mbid == "lfm"
    result = fetch_listens("u", 0, 10, delay=0, transport=transport_for(base))
    assert result[0].release_mbid == ""
