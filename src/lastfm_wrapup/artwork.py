import json
import time
from pathlib import Path

import requests

USER_AGENT = "lastfm-wrapup/0.1 (+https://github.com/bcix3/Lasftm-wrapup)"
DEEZER_SEARCH = "https://api.deezer.com/search/artist"
CAA_ROOT = "https://coverartarchive.org/release"


def load_overrides(path):
    path = Path(path)
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def album_art_url(release_mbid, size=250):
    if not release_mbid:
        return None
    return f"{CAA_ROOT}/{release_mbid}/front-{size}"


def default_transport(url, params):
    response = requests.get(
        url, params=params, headers={"User-Agent": USER_AGENT}, timeout=20
    )
    response.raise_for_status()
    return response.json()


def fetch_artist_images(names, cache_path=None, delay=0.4, transport=None):
    transport = transport or default_transport
    cache = {}
    if cache_path and Path(cache_path).exists():
        cache = json.loads(Path(cache_path).read_text())
    images = {}
    changed = False
    for name in names:
        if name in cache:
            images[name] = cache[name]
            continue
        url = None
        try:
            payload = transport(DEEZER_SEARCH, {"q": name, "limit": 1})
            results = payload.get("data", [])
            if results:
                url = results[0].get("picture_medium") or results[0].get("picture")
        except (requests.RequestException, ValueError):
            url = None
        images[name] = url
        if url:
            cache[name] = url
            changed = True
        if delay:
            time.sleep(delay)
    if changed and cache_path:
        path = Path(cache_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cache))
    return images
