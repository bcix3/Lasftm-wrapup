import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import requests

API_ROOT = "https://api.listenbrainz.org"
USER_AGENT = "lastfm-wrapup/0.1 (+https://github.com/bcix3/Lasftm-wrapup)"
PAGE_SIZE = 1000


@dataclass
class Scrobble:
    listened_at: int
    artist: str
    track: str
    album: str = ""
    release_mbid: str = ""


def default_transport(url, params):
    for attempt in range(4):
        try:
            response = requests.get(
                url,
                params=params,
                headers={"User-Agent": USER_AGENT},
                timeout=30,
            )
        except requests.ConnectionError:
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise
        if response.status_code == 429 and attempt < 3:
            time.sleep(5 * (attempt + 1))
            continue
        response.raise_for_status()
        return response.json()
    raise RuntimeError("unreachable")


def _parse_listen(raw):
    meta = raw.get("track_metadata", {})
    mapping = meta.get("mbid_mapping", {})
    additional = meta.get("additional_info", {})
    release_mbid = (
        mapping.get("caa_release_mbid")
        or mapping.get("release_mbid")
        or additional.get("lastfm_release_mbid")
        or ""
    )
    return Scrobble(
        listened_at=int(raw["listened_at"]),
        artist=meta.get("artist_name", ""),
        track=meta.get("track_name", ""),
        album=meta.get("release_name") or "",
        release_mbid=release_mbid,
    )


def fetch_listens(username, start_ts, end_ts, delay=1.0, transport=None):
    transport = transport or default_transport
    url = f"{API_ROOT}/1/user/{username}/listens"
    scrobbles = []
    seen = set()
    max_ts = end_ts
    while True:
        payload = transport(url, {"max_ts": max_ts, "count": PAGE_SIZE})
        batch = payload.get("payload", {}).get("listens", [])
        if not batch:
            break
        oldest = min(int(item["listened_at"]) for item in batch)
        for raw in batch:
            scrobble = _parse_listen(raw)
            key = (
                scrobble.listened_at,
                scrobble.artist,
                scrobble.track,
                scrobble.album,
            )
            if key in seen:
                continue
            seen.add(key)
            if start_ts <= scrobble.listened_at <= end_ts:
                scrobbles.append(scrobble)
        if oldest <= start_ts or oldest == max_ts:
            break
        max_ts = oldest
        if delay:
            time.sleep(delay)
    scrobbles.sort(key=lambda s: s.listened_at)
    return scrobbles


def save_cache(path, scrobbles):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([asdict(s) for s in scrobbles]))


def load_cache(path):
    data = json.loads(Path(path).read_text())
    return [Scrobble(**item) for item in data]
