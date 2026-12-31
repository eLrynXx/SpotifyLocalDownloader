from pathlib import Path
import re
import requests
from ytmusicapi import YTMusic
from yt_dlp import YoutubeDL
from mutagen.mp3 import MP3
from mutagen.id3 import TIT2, TPE1, TALB, APIC

CARPETA = Path(r"C:\MotivosDeWorks\SpotifyLocal")
CARPETA.mkdir(parents=True, exist_ok=True)

busqueda = input("¿Qué canción quieres descargar?: ")
cancion = YTMusic().search(busqueda, filter="songs")[0]
nombre = re.sub(r'[\\/:*?"<>|]', "", f"{cancion['artists'][0]['name']} - {cancion['title']}").strip(" .")
url = f"https://www.youtube.com/watch?v={cancion['videoId']}"

opciones = {
    "format": "bestaudio/best",
    "outtmpl": str(CARPETA / f"{nombre}.%(ext)s"),
    "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"}],
}
with YoutubeDL(opciones) as ydl:
    ydl.download([url])

mp3 = CARPETA / f"{nombre}.mp3"
url_foto = re.sub(r"=w\d+-h\d+.*", "=w600-h600-l90-rj", cancion["thumbnails"][-1]["url"])
foto = requests.get(url_foto).content

audio = MP3(mp3)
if audio.tags is None:
    audio.add_tags()
audio.tags.add(TIT2(encoding=3, text=cancion["title"]))
audio.tags.add(TPE1(encoding=3, text=cancion["artists"][0]["name"]))
audio.tags.add(TALB(encoding=3, text=(cancion.get("album") or {}).get("name", "Single")))
audio.tags.add(APIC(encoding=3, mime="image/jpeg", type=3, desc="Cover", data=foto))
audio.save(v2_version=3)
print("Listo con carátula HD:", mp3)