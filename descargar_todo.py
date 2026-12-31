# descargar_todo.py
import csv
import re
import time
from pathlib import Path

import requests
import yt_dlp
from mutagen.id3 import APIC, ID3, TALB, TIT2, TPE1
from ytmusicapi import YTMusic

CSV = Path(__file__).with_name("canciones.csv")
SALIDA = Path(r"C:\MotivosDeWorks\SpotifyLocal")


def limpiar(texto):
    return re.sub(r'[<>:"/\\|?*]', "_", texto).strip(" .")[:150] or "sin_nombre"


def descargar(yt, titulo, artista, carpeta):
    nombre = limpiar(f"{artista} - {titulo}")
    final = carpeta / f"{nombre}.mp3"
    if final.exists():
        return

    res = yt.search(f"{titulo} {artista}", filter="songs", limit=1)
    if not res:
        raise ValueError("sin resultados")
    cancion = res[0]

    temporal = carpeta / f"{nombre}.tmp.mp3"
    opciones = {
        "format": "bestaudio/best",
        "outtmpl": str(carpeta / f"{nombre}.tmp").replace("%", "%%") + ".%(ext)s",
        "postprocessors": [{"key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3", "preferredquality": "320"}],
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }
    with yt_dlp.YoutubeDL(opciones) as ydl:
        ydl.download([f"https://music.youtube.com/watch?v={cancion['videoId']}"])

    tags = ID3()
    tags.add(TIT2(encoding=1, text=cancion["title"]))
    tags.add(TPE1(encoding=1, text=", ".join(a["name"] for a in cancion["artists"])))
    tags.add(TALB(encoding=1, text=(cancion.get("album") or {}).get("name", "")))
    url = re.sub(r"=w\d+-h\d+", "=w600-h600", cancion["thumbnails"][-1]["url"])
    img = requests.get(url, timeout=20)
    img.raise_for_status()
    tags.add(APIC(encoding=1, mime="image/jpeg", type=3, desc="Cover", data=img.content))
    tags.save(temporal, v2_version=3)
    temporal.rename(final)


def main():
    yt = YTMusic()
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        filas = list(csv.DictReader(f))

    fallos = []
    for i, fila in enumerate(filas, 1):
        titulo = fila.get("Track name", "")
        artista = fila.get("Artist name", "")
        if not titulo:
            continue
        carpeta = SALIDA / limpiar(fila.get("Playlist name") or "Importadas")
        carpeta.mkdir(parents=True, exist_ok=True)
        print(f"[{i}/{len(filas)}] {artista} - {titulo}")
        try:
            descargar(yt, titulo, artista, carpeta)
        except Exception as e:
            print("   FALLO:", e)
            fallos.append(f"{artista} - {titulo}: {e}")
        time.sleep(2)

    Path(__file__).with_name("fallos.txt").write_text("\n".join(fallos), encoding="utf-8")
    print(f"Terminado. Fallos: {len(fallos)}")


if __name__ == "__main__":
    main()