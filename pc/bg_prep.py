"""Versión liviana de una canción para el modo segundo plano de Sound3DS (1.0.0 o más nuevo).

La consola toca esas versiones mientras corre un juego: WAV IMA ADPCM (4 bits por
muestra), que casi no gasta procesador. Una 2DS tarda varios minutos en convertir un
álbum; el PC, segundos. Se envían como "<canción>.mp3.s3bg" después de la canción y la
consola las guarda aparte, enlazadas a ella: no aparecen en la biblioteca.

Se convierten al momento de enviarlas y se borran al terminar (unos 2,6 MB por minuto).
Los .aac no se incluyen: libsndfile no los lee, así que los convierte la consola.
"""
import functools
import os
import struct
import tempfile

from flac_prep import MAX_RATE, target_rate

LIGHT_EXT = ".s3bg"
SOURCE_EXT = (".mp3", ".flac")
BLOCK = 65536


@functools.lru_cache(maxsize=None)
def can_convert():
    try:
        import numpy, soundfile, soxr  # noqa: F401
        return "MP3" in soundfile.available_formats()
    except Exception:
        return False


def estimate(seconds):
    """Tamaño aproximado, hasta que esté convertida."""
    return int(seconds * 44500)


def _fix_fact(path, frames):
    """libsndfile anota mal la duración en estéreo; con ella la consola descarta el relleno."""
    with open(path, "r+b") as f:
        head = f.read(256)
        i = head.find(b"fact")
        if i >= 0 and struct.unpack("<I", head[i + 4:i + 8])[0] == 4:
            f.seek(i + 8)
            f.write(struct.pack("<I", frames))


def convert(src_path):
    """Convierte a un archivo temporal y devuelve su ruta (borrarlo es tarea de quien llama)."""
    import numpy as np
    import soundfile as sf
    import soxr

    fd, out = tempfile.mkstemp(prefix="sound3ds-share-", suffix=".wav")
    os.close(fd)
    try:
        with sf.SoundFile(src_path) as src:
            rate, ch = src.samplerate, min(src.channels, 2)
            out_rate = target_rate(rate) if rate > MAX_RATE else rate
            rs = soxr.ResampleStream(rate, out_rate, ch, dtype="float32", quality="HQ") if out_rate != rate else None
            frames = 0
            with sf.SoundFile(out, "w", out_rate, ch, "IMA_ADPCM", format="WAV") as dst:
                def write(y):
                    nonlocal frames
                    if len(y):
                        dst.write((np.clip(y, -1.0, 1.0) * 32767.0).astype("int16"))
                        frames += len(y)
                for block in src.blocks(blocksize=BLOCK, dtype="float32", always_2d=True):
                    block = block[:, :ch]
                    write(rs.resample_chunk(block) if rs else block)
                if rs:
                    write(rs.resample_chunk(np.zeros((0, ch), dtype="float32"), last=True))
        if not frames:
            raise ValueError("sin audio")
        _fix_fact(out, frames)
        return out
    except BaseException:
        os.remove(out)
        raise
