"""Prepara la biblioteca de Sound3DS en la tarjeta SD, desde el PC.

Lee las etiquetas de la música y escribe el mismo índice que la app guarda en
/3ds/sound3ds/library.idx (versión 3, desde Sound3DS 1.1.0), para que la consola no
tenga que leer canción por canción. Las reglas son las de la app: source/tags.c,
source/localdb.c y source/localscan.c; si cambian allá, cambian acá.
"""
import os
import struct
import sys
import threading
import unicodedata

MAX_TRACKS = 10000
PATH_MAX = 256
MAX_DEPTH = 3
MUSIC_DIRS = ("music", "3ds/sound3ds/music")
INDEX = "3ds/sound3ds/library.idx"
EXTS = (b".mp3", b".aac", b".flac")
MAGIC, VERSION = 0x494C3353, 3
HEADER, REC = struct.Struct("<8I"), struct.Struct("<9I2H")
AAC, FLAC = 1, 2
TITLE, ARTIST, ALBUM = 128, 64, 96      # bytes en la consola, con el cero final


# ---- Etiquetas (source/tags.c) ----

def _syncsafe(b):
    return (b[0] & 127) << 21 | (b[1] & 127) << 14 | (b[2] & 127) << 7 | b[3] & 127


def _cut(b, size):
    return b.split(b"\0", 1)[0][:size - 1]


def _int(b):
    """atoi: espacios, signo y dígitos del comienzo."""
    s = b.split(b"\0", 1)[0].lstrip(b" \t\n\v\f\r")
    sign = -1 if s[:1] == b"-" else 1
    if s[:1] in (b"-", b"+"):
        s = s[1:]
    n = 0
    for c in s:
        if not 48 <= c <= 57:
            break
        n = n * 10 + c - 48
    return sign * n


def _id3_text(b, size):
    enc, p = b[0], b[1:]
    if enc == 3:
        return _cut(p, size)
    if enc == 0:
        codes = p.split(b"\0", 1)[0]
    else:
        big = enc == 2
        if enc == 1 and len(p) >= 2:
            big = p[:2] == b"\xfe\xff"
            p = p[2:]
        n = len(p) // 2
        codes = struct.unpack((">" if big else "<") + "%dH" % n, p[:n * 2])
    out = b""
    for c in codes:
        if c == 0:
            break
        if 0xD800 <= c <= 0xDFFF:
            continue
        u = chr(c).encode()
        if len(out) + len(u) >= size:
            break
        out += u
    return out


def _read_id3(f, t):
    f.seek(0)
    h = f.read(10)
    if len(h) != 10 or h[:3] != b"ID3" or not 2 <= h[3] <= 4:
        return
    ver, end, pos = h[3], 10 + _syncsafe(h[6:]), 10
    if h[5] & 0x40 and ver >= 3:
        ext = f.read(4)
        if len(ext) != 4:
            return
        pos += _syncsafe(ext) if ver == 4 else int.from_bytes(ext, "big") + 4
    idn, hn = (3, 6) if ver == 2 else (4, 10)
    names = {b"TT2": "title", b"TP1": "artist", b"TAL": "album", b"TP2": "album_artist", b"TRK": "track",
             b"TLE": "ms", b"PIC": "pic"} if ver == 2 else \
            {b"TIT2": "title", b"TPE1": "artist", b"TALB": "album", b"TPE2": "album_artist", b"TRCK": "track",
             b"TLEN": "ms", b"APIC": "pic"}
    while pos + hn <= end:
        f.seek(pos)
        fr = f.read(hn)
        if len(fr) != hn or fr[0] == 0:
            break
        size = _syncsafe(fr[4:]) if ver == 4 else int.from_bytes(fr[idn:idn + idn], "big")
        data = pos + hn
        if size == 0 or data + size > end:
            break
        what = names.get(fr[:idn])
        if what == "pic":
            if not t["cover_len"]:
                _read_picture(f, t, ver, data, size)
        elif what:
            n = min(size, 512)
            b = f.read(n)
            if len(b) == n:
                if what in ("track", "ms"):
                    t[what] = _int(_id3_text(b, 16))
                else:
                    t[what] = _id3_text(b, SIZES[what])
        pos = data + size


def _read_picture(f, t, ver, data, size):
    n = min(size, 256)
    b = f.read(n)
    if len(b) != n or n <= 4:
        return
    i = 1
    if ver == 2:
        i += 3
    else:
        while i < n and b[i]:
            i += 1
        i += 1
    i += 1
    if b[0] in (1, 2):
        while i + 1 < n and (b[i] or b[i + 1]):
            i += 2
        i += 2
    else:
        while i < n and b[i]:
            i += 1
        i += 1
    if i < n:
        t["cover_off"], t["cover_len"] = data + i, size - i


def _flac_start(f):
    f.seek(0)
    h = f.read(10)
    f.seek(10 + _syncsafe(h[6:]) if len(h) == 10 and h[:3] == b"ID3" else 0)
    return f.read(4) == b"fLaC"


def _u32(f, fmt=">I"):
    b = f.read(4)
    if len(b) != 4:
        raise EOFError
    return struct.unpack(fmt, b)[0]


def _read_vorbis(f, end, t):
    f.seek(_u32(f, "<I"), 1)
    for _ in range(_u32(f, "<I")):
        if f.tell() + 4 > end:
            return
        n = _u32(f, "<I")
        if f.tell() + n > end:
            return
        if n >= 256:
            f.seek(n, 1)
            continue
        e = f.read(n)
        if len(e) != n:
            return
        key, eq, val = e.split(b"\0", 1)[0].partition(b"=")
        what = {b"title": "title", b"artist": "artist", b"album": "album", b"albumartist": "album_artist",
                b"album artist": "album_artist", b"tracknumber": "track"}.get(key.lower()) if eq else None
        if what == "track":
            t["track"] = _int(val[:15])
        elif what:
            t[what] = _cut(val, SIZES[what])


def _read_flac(f, t, file_size):
    marker = _flac_start(f)
    start = f.tell()
    b = f.read(38)
    if marker and len(b) == 38 and b[0] & 127 == 0:
        si = b[4:]
        rate = si[10] << 12 | si[11] << 4 | si[12] >> 4
        total = (si[13] & 15) << 32 | int.from_bytes(si[14:18], "big")
        if rate and total:
            t["ms"] = total * 1000 // rate & 0xFFFFFFFF
    f.seek(start)
    best = None
    for _ in range(64):
        h = f.read(4)
        if len(h) != 4:
            return
        begin = f.tell()
        end = begin + int.from_bytes(h[1:], "big")
        if end > file_size:
            return
        try:
            if h[0] & 127 == 4:
                _read_vorbis(f, end, t)
            elif h[0] & 127 == 6 and best != 3:
                kind = _u32(f)
                f.seek(_u32(f), 1)
                f.seek(_u32(f) + 16, 1)
                n = _u32(f)
                if n and f.tell() + n <= end and (not t["cover_len"] or kind == 3):
                    t["cover_off"], t["cover_len"], best = f.tell(), n, kind
        except EOFError:
            pass
        if h[0] & 128:
            return
        f.seek(end)


SIZES = {"title": TITLE, "artist": ARTIST, "album": ALBUM, "album_artist": ARTIST}


def _name_info(path):
    """"Artista - Título.mp3", o el nombre y la carpeta."""
    folder, _, name = path.rpartition(b"/")
    base = name[:127]
    if b"." in base:
        base = base.rpartition(b".")[0]
    artist, dash, title = base.partition(b" - ")
    if dash:
        return title[:TITLE - 1], artist[:ARTIST - 1]
    return base[:TITLE - 1], folder.rpartition(b"/")[2][:ARTIST - 1]


def read_track(real, path, size):
    """Registro de una canción, o None si no se pudo leer (la leerá la consola)."""
    flac = path.lower().endswith(b".flac")
    t = {"title": b"", "artist": b"", "album": b"", "album_artist": b"", "track": 0, "ms": 0,
         "cover_off": 0, "cover_len": 0}
    try:
        with open(real, "rb") as f:
            _read_flac(f, t, size) if flac else _read_id3(f, t)
    except OSError:
        return None
    if not t["title"] or not t["artist"]:
        title, artist = _name_info(path)
        t["title"] = t["title"] or title
        t["artist"] = t["artist"] or artist
    t["path"], t["size"] = path, size
    t["track"] = min(max(t["track"], 0), 0xFFFF)
    t["ms"] = min(max(t["ms"], 0), 0xFFFFFFFF)
    t["flags"] = FLAC if flac else AAC if path.lower().endswith(b".aac") else 0
    return t


# ---- Índice (source/localdb.c) ----

def _sum(data):
    h = 0
    for w in struct.unpack("<%dI" % (len(data) // 4), data):
        h = (h ^ w) * 16777619 & 0xFFFFFFFF
    return h


def _rank(t):
    album = t["album"].lower()
    if not album:
        return 2
    if album == b"soundcloud":
        return 0
    rest = t["path"].lower()
    head = b"sdmc:/music/" + album + b"/"
    return 0 if album == t["album_artist"].lower() and rest.startswith(head) and b"/" not in rest[len(head):] else 1


def _order(t):
    return (_rank(t), t["album"].lower(), t["track"] or 100000, t["title"].lower(), t["artist"].lower(),
            t["path"].lower())


def dump(tracks):
    text, seen, recs = bytearray(b"\0"), {b"": 0}, bytearray()

    def put(s):
        if s not in seen:
            seen[s] = len(text)
            text.extend(s + b"\0")
        return seen[s]
    for t in sorted(tracks, key=_order):
        recs += REC.pack(put(t["path"]), put(t["title"]), put(t["artist"]), put(t["album"]), put(t["album_artist"]),
                         t["ms"], t["cover_off"], t["cover_len"], t["size"], t["track"], t["flags"])
    text += b"\0" * (4 - len(text) % 4)
    body = bytes(recs + text)
    return HEADER.pack(MAGIC, VERSION, REC.size, len(tracks), len(text), _sum(body), 0, 0) + body


# ---- Tarjeta ----

def is_card(root):
    return os.path.isdir(os.path.join(root, "Nintendo 3DS")) or os.path.isdir(os.path.join(root, "3ds"))


def find_card(path):
    """Raíz de la tarjeta que contiene una carpeta, o None."""
    path = os.path.abspath(path)
    while True:
        if is_card(path):
            return path
        up = os.path.dirname(path)
        if up == path:
            return None
        path = up


def songs_in(root):
    """(archivo, ruta en la consola, tamaño) de toda la música que ve la app."""
    def walk(real, path, depth):
        subdirs = []
        try:
            entries = list(os.scandir(real))
        except OSError:
            return
        for e in entries:
            name = unicodedata.normalize("NFC", e.name) if sys.platform == "darwin" else e.name
            try:
                full = path + b"/" + name.encode()
                is_dir = e.is_dir()
                if name.startswith(".") or len(full) >= PATH_MAX or not (is_dir or name.encode().lower().endswith(EXTS)):
                    continue
                if is_dir:
                    subdirs.append((e.path, full))
                elif len(name.encode()) > 4:
                    yield e.path, full, e.stat().st_size
            except (OSError, UnicodeError):
                continue
        if depth < MAX_DEPTH:
            for r, p in subdirs:
                yield from walk(r, p, depth + 1)
    for d in MUSIC_DIRS:
        yield from walk(os.path.join(root, *d.split("/")), b"sdmc:/" + d.encode(), 0)


def prepare(root, progress=lambda done, total: None, stop=lambda: False):
    """Escribe el índice de la tarjeta. Devuelve (canciones, fuera del límite)."""
    file = os.path.join(root, *INDEX.split("/"))
    found = list(songs_in(root))
    left_out = max(0, len(found) - MAX_TRACKS)
    found = found[:MAX_TRACKS]
    tracks = []
    for i, (real, path, size) in enumerate(found):
        if stop():
            return None
        progress(i, len(found))
        t = read_track(real, path, size)
        if t:
            tracks.append(t)
    if tracks:
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(file + ".tmp", "wb") as f:   # un corte nunca deja el índice a medias
            f.write(dump(tracks))
            f.flush()
            os.fsync(f.fileno())
        os.replace(file + ".tmp", file)
    return len(tracks), left_out


class Job:
    """Preparación en segundo plano, consultada por la interfaz."""

    def __init__(self):
        self.lock = threading.Lock()
        self.info = {"state": "idle"}
        self.cancelled = False

    def status(self):
        with self.lock:
            return dict(self.info)

    def _set(self, **kw):
        with self.lock:
            self.info = kw

    def start(self, root):
        with self.lock:
            if self.info["state"] == "working":
                return
            self.info = {"state": "working", "path": root, "done": 0, "total": 0}
            self.cancelled = False
        threading.Thread(target=self._run, args=(root,), daemon=True).start()

    def cancel(self):
        self.cancelled = True

    def _run(self, root):
        try:
            r = prepare(root, lambda d, n: self._set(state="working", path=root, done=d, total=n), lambda: self.cancelled)
            if r is None:
                self._set(state="idle")
            else:
                self._set(state="done", path=root, songs=r[0], left_out=r[1])
        except OSError as e:
            self._set(state="error", path=root, error=str(e))
