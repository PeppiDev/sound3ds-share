"""Letras para Sound3DS (1.0.0 o más nuevo), enviadas como "<canción>.lrc".

Primero se usa la letra propia: un .lrc junto a la canción o la guardada en sus
etiquetas. Con la casilla marcada, las que no tengan una letra con tiempos se
buscan en LRCLIB (https://lrclib.net), una base gratuita y sin cuenta: se le envían
el título, el artista, el álbum y la duración. Nada más, y nunca sin la casilla.
"""
import json
import os
import re
import threading
import urllib.error
import urllib.parse
import urllib.request

from mutagen import File as MutagenFile
from mutagen.flac import FLAC
from mutagen.id3 import ID3

from sc_account import ssl_context

LRC_EXT = ".lrc"
API = "https://lrclib.net/api"
USER_AGENT = "Sound3DS-Share"
MAX_BYTES = 128 * 1024
MAX_DIFF = 3         # segundos: con otra duración es otra versión y los tiempos no calzan

_STAMP = re.compile(r"^\s*\[\d{1,4}:\d{1,2}(?:[.:,]\d+)?\]", re.M)
_CACHE = {}
_CACHE_LOCK = threading.Lock()


def is_synced(text):
    return bool(text and _STAMP.search(text))


def _decode(data):
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("latin-1")


def _sidecar(path):
    stem = os.path.splitext(path)[0]
    for ext in (LRC_EXT, LRC_EXT.upper()):
        try:
            if 0 < os.path.getsize(stem + ext) <= MAX_BYTES:
                with open(stem + ext, "rb") as f:
                    return _decode(f.read()).strip()
        except OSError:
            continue
    return ""


def _from_sylt(frame):
    """SYLT (en milisegundos) a LRC. Una sílaba sin salto de línea delante sigue la línea anterior."""
    if frame.format != 2:
        return ""
    by_line = any("\n" in text for text, _ in frame.text)
    out = []
    for text, ms in frame.text:
        clean = text.replace("\r", "").replace("\n", " ").strip("\0")
        if out and by_line and not text.startswith(("\n", "\r")):
            out[-1] += clean
        else:
            out.append("[%02d:%02d.%02d]%s" % (ms // 60000, ms // 1000 % 60, ms % 1000 // 10, clean.strip()))
    return "\n".join(out)


def _embedded(path):
    found = []
    try:
        if path.lower().endswith(".flac"):
            tags = FLAC(path)
            for key in ("syncedlyrics", "lyrics", "unsyncedlyrics"):
                found += [str(v).strip() for v in tags.get(key) or []]
        else:
            tags = ID3(path)
            found = [_from_sylt(f) for f in tags.getall("SYLT")]
            found += [str(f.text).strip() for f in tags.getall("USLT")]
    except Exception:
        return ""
    found = [t for t in found if t]
    return next((t for t in found if is_synced(t)), found[0] if found else "")


def own(path):
    """Letra que ya tiene la canción ("" si no tiene). Se prefiere la que trae tiempos."""
    side = _sidecar(path)
    if is_synced(side):
        return side
    tag = _embedded(path)
    return tag if is_synced(tag) or not side else side


def _get(path, params):
    req = urllib.request.Request(API + path + "?" + urllib.parse.urlencode(params), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15, context=ssl_context()) as r:
        return json.loads(r.read(4 * 1024 * 1024).decode("utf-8"))


def _norm(s):
    return re.sub(r"[\W_]+", "", (s or "").casefold())


def _simple(title):
    """Sin "(feat. X)", "[Remastered 2011]" ni "- Remastered": así aparece en más discos."""
    t = re.sub(r"\s*[(\[](?:feat|ft|with|remaster|explicit|bonus|\d{4} remaster)[^)\]]*[)\]]", "", title, flags=re.I)
    t = re.sub(r"\s+-\s+(?:\d{4}\s+)?remaster.*$", "", t, flags=re.I)
    return t.strip() or title


def _search(title, artist, seconds):
    want = _norm(artist.split(",")[0].split(" feat")[0])
    best = None
    for r in _get("/search", {"track_name": _simple(title), "artist_name": artist}):
        diff = abs((r.get("duration") or 0) - seconds)
        name = _norm(r.get("artistName"))
        if diff > MAX_DIFF or not (want in name or name in want) or _norm(_simple(title)) != _norm(_simple(r.get("trackName") or "")):
            continue
        rank = (not r.get("syncedLyrics"), diff)
        if (r.get("syncedLyrics") or r.get("plainLyrics")) and (best is None or rank < best[0]):
            best = (rank, r)
    return best[1] if best else None


def find(title, artist, album, seconds):
    """Letra de LRCLIB, "" si no la tiene. Lanza OSError si no hay conexión."""
    if not title or not artist or seconds <= 0:
        return ""
    key = (title, artist, album, round(seconds))
    with _CACHE_LOCK:
        if key in _CACHE:
            return _CACHE[key]
    hit = None
    try:
        hit = _get("/get", {"track_name": title, "artist_name": artist, "album_name": album or "", "duration": round(seconds)})
    except urllib.error.HTTPError as e:
        if e.code not in (400, 404):
            raise
    if not hit or not hit.get("syncedLyrics"):
        hit = _search(title, artist, seconds) or hit
    text = ((hit or {}).get("syncedLyrics") or (hit or {}).get("plainLyrics") or "").strip()
    with _CACHE_LOCK:
        _CACHE[key] = text
    return text


def resolve(path, song, mine, online):
    """Bytes del .lrc para enviar, o None si la canción no tiene letra."""
    text = mine
    if online and not is_synced(mine):
        try:
            seconds = MutagenFile(path).info.length
        except Exception:
            seconds = 0
        try:
            got = find(song.get("title") or "", song.get("artist") or song.get("album_artist") or "", song.get("album") or "", seconds)
        except (OSError, ValueError) as e:
            print(f"LRCLIB no respondió: {e}", flush=True)
            got = ""
        if got and (is_synced(got) or not mine):
            text = got
    data = text.encode("utf-8")
    return data if 0 < len(data) <= MAX_BYTES else None
