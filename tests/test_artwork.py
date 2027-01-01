import requests

from lastfm_wrapup.artwork import (
    album_art_url,
    fetch_artist_images,
    load_overrides,
)


def test_load_overrides_missing_and_present(tmp_path):
    assert load_overrides(tmp_path / "nope.json") == {}
    path = tmp_path / "overrides.json"
    path.write_text('{"artist:X": "https://img/x.jpg"}')
    assert load_overrides(path) == {"artist:X": "https://img/x.jpg"}


def test_album_art_url():
    assert album_art_url("abc-123") == (
        "https://coverartarchive.org/release/abc-123/front-250"
    )
    assert album_art_url("") is None
    assert album_art_url(None) is None


def test_fetch_artist_images_parses_deezer():
    def transport(url, params):
        assert params["q"] == "Mark Lanegan"
        return {"data": [{"picture_medium": "https://img/250.jpg"}]}

    images = fetch_artist_images(["Mark Lanegan"], delay=0, transport=transport)

    assert images == {"Mark Lanegan": "https://img/250.jpg"}


def test_fetch_artist_images_handles_failures():
    def failing(url, params):
        raise requests.ConnectionError("down")

    assert fetch_artist_images(["X"], delay=0, transport=failing) == {"X": None}

    def empty(url, params):
        return {"data": []}

    assert fetch_artist_images(["Y"], delay=0, transport=empty) == {"Y": None}


def test_fetch_artist_images_uses_cache(tmp_path):
    cache = tmp_path / "art.json"
    cache.write_text('{"Cached": "https://img/cached.jpg"}')

    def transport(url, params):
        raise AssertionError("cached names must not be fetched")

    images = fetch_artist_images(
        ["Cached"], cache_path=cache, delay=0, transport=transport
    )

    assert images == {"Cached": "https://img/cached.jpg"}


def test_fetch_artist_images_writes_cache(tmp_path):
    cache = tmp_path / "art.json"

    def transport(url, params):
        return {"data": [{"picture_medium": "https://img/new.jpg"}]}

    fetch_artist_images(["New"], cache_path=cache, delay=0, transport=transport)

    assert cache.read_text() == '{"New": "https://img/new.jpg"}'
