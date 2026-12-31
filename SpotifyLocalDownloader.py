# SpotifyLocalDownloader.py
import csv
import json
import re
import sys
import threading
import time
from io import BytesIO
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
import requests
from mutagen.id3 import APIC, TALB, TIT2, TPE1
from mutagen.mp3 import MP3
from PIL import Image
from yt_dlp import YoutubeDL
from ytmusicapi import YTMusic

from descargar_todo import descargar as descargar_cancion, limpiar

ctk.set_appearance_mode("dark")
BASE_DIR = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
CONFIG_FILE = BASE_DIR / "config.json"
CARPETA_DEFAULT = r"C:\MotivosDeWorks\SpotifyLocal"

ytm = YTMusic()
resultados = []
tarjetas = []
indice_sel = None
caratula_ref = None


def cargar_carpeta():
    if CONFIG_FILE.exists():
        ruta = json.loads(CONFIG_FILE.read_text(encoding="utf-8")).get("carpeta", CARPETA_DEFAULT)
        return Path(ruta)
    return Path(CARPETA_DEFAULT)


def guardar_carpeta(ruta):
    CONFIG_FILE.write_text(json.dumps({"carpeta": str(ruta)}, indent=2), encoding="utf-8")


carpeta_destino = cargar_carpeta()
carpeta_destino.mkdir(parents=True, exist_ok=True)


def elegir_carpeta():
    global carpeta_destino
    nueva = filedialog.askdirectory(initialdir=carpeta_destino)
    if nueva:
        carpeta_destino = Path(nueva)
        carpeta_destino.mkdir(parents=True, exist_ok=True)
        guardar_carpeta(carpeta_destino)
        lbl_carpeta.configure(text=f"📁 {carpeta_destino}")


def buscar(event=None):
    texto = entrada.get().strip()
    if not texto:
        return
    estado.configure(text="Buscando en YouTube Music...", text_color="#b3b3b3")

    def tarea():
        global resultados
        try:
            resultados = ytm.search(texto, filter="songs")[:5]
            ventana.after(0, mostrar_resultados)
        except Exception as err:
            ventana.after(0, lambda e=err: estado.configure(text=f"Error al buscar: {e}", text_color="#ff5555"))

    threading.Thread(target=tarea, daemon=True).start()


def mostrar_resultados():
    global tarjetas, indice_sel
    for t in tarjetas:
        t.destroy()
    tarjetas = []
    indice_sel = None

    for i, c in enumerate(resultados):
        btn = ctk.CTkButton(
            frame_lista, text=f"{c['title']}\n{c['artists'][0]['name']}", anchor="w",
            height=52, corner_radius=10, fg_color="#1f1f1f", hover_color="#2a2a2a",
            text_color="white", font=("Segoe UI", 12),
            command=lambda idx=i: seleccionar(idx),
        )
        btn.pack(fill="x", pady=4, padx=4)
        tarjetas.append(btn)

    if resultados:
        seleccionar(0)
        estado.configure(text="Elige una canción y pulsa Descargar MP3.", text_color="#b3b3b3")
    else:
        estado.configure(text="Sin resultados.", text_color="#ffaa00")


def seleccionar(idx):
    global indice_sel
    indice_sel = idx
    for i, btn in enumerate(tarjetas):
        if i == idx:
            btn.configure(fg_color="#1DB954", hover_color="#1ed760", text_color="black")
        else:
            btn.configure(fg_color="#1f1f1f", hover_color="#2a2a2a", text_color="white")

    c = resultados[idx]
    lbl_titulo.configure(text=c["title"])
    lbl_artista.configure(text=c["artists"][0]["name"])
    lbl_album.configure(text=(c.get("album") or {}).get("name", "Single"))
    btn_descargar.configure(state="normal")

    url_foto = re.sub(r"=w\d+-h\d+.*", "=w400-h400-l90-rj", c["thumbnails"][-1]["url"])

    def cargar_foto():
        try:
            datos = requests.get(url_foto, timeout=10).content
            img = Image.open(BytesIO(datos))
            ventana.after(0, lambda: poner_caratula(idx, img))
        except Exception:
            pass

    threading.Thread(target=cargar_foto, daemon=True).start()


def poner_caratula(idx, img):
    global caratula_ref
    if indice_sel != idx:
        return
    caratula_ref = ctk.CTkImage(light_image=img, dark_image=img, size=(165, 165))
    lbl_caratula.configure(image=caratula_ref, text="")


def descargar():
    if indice_sel is None:
        return
    cancion = resultados[indice_sel]
    btn_descargar.configure(state="disabled")
    barra.configure(mode="indeterminate")
    barra.start()
    estado.configure(text=f"Descargando: {cancion['title']}...", text_color="#1DB954")

    def tarea():
        try:
            carpeta_destino.mkdir(parents=True, exist_ok=True)
            artista = cancion["artists"][0]["name"]
            titulo = cancion["title"]
            nombre = re.sub(r'[\\/:*?"<>|]', "", f"{artista} - {titulo}").strip(" .")
            opciones = {
                "format": "bestaudio/best",
                "outtmpl": str(carpeta_destino / f"{nombre}").replace("%", "%%") + ".%(ext)s",
                "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"}],
                "quiet": True,
                "no_warnings": True,
            }
            if (BASE_DIR / "ffmpeg.exe").exists():
                opciones["ffmpeg_location"] = str(BASE_DIR)

            with YoutubeDL(opciones) as ydl:
                ydl.download([f"https://www.youtube.com/watch?v={cancion['videoId']}"])

            mp3 = carpeta_destino / f"{nombre}.mp3"
            url_foto = re.sub(r"=w\d+-h\d+.*", "=w600-h600-l90-rj", cancion["thumbnails"][-1]["url"])
            foto = requests.get(url_foto, timeout=15).content

            audio = MP3(mp3)
            if audio.tags is None:
                audio.add_tags()
            audio.tags.add(TIT2(encoding=1, text=titulo))
            audio.tags.add(TPE1(encoding=1, text=artista))
            audio.tags.add(TALB(encoding=1, text=(cancion.get("album") or {}).get("name", "Single")))
            audio.tags.add(APIC(encoding=1, mime="image/jpeg", type=3, desc="Cover", data=foto))
            audio.save(v2_version=3)

            ventana.after(0, lambda: finalizar(f"¡Listo! {nombre}.mp3", "#1DB954", True))
        except Exception as err:
            ventana.after(0, lambda e=err: finalizar(f"Error: {e}", "#ff5555", False))

    threading.Thread(target=tarea, daemon=True).start()


def finalizar(mensaje, color, ok):
    barra.stop()
    barra.configure(mode="determinate")
    barra.set(1 if ok else 0)
    estado.configure(text=mensaje, text_color=color)
    btn_descargar.configure(state="normal")


def importar_csv():
    ruta = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
    if not ruta:
        return
    btn_csv.configure(state="disabled")
    threading.Thread(target=bajar_csv, args=(ruta, carpeta_destino), daemon=True).start()


def avisar(texto):
    ventana.after(0, lambda: estado.configure(text=texto, text_color="#1DB954"))


def bajar_csv(ruta, destino):
    fallos = []
    try:
        with open(ruta, encoding="utf-8-sig", newline="") as f:
            filas = [x for x in csv.DictReader(f) if x.get("Track name")]
        if not filas:
            avisar("CSV vacío o sin la columna 'Track name'")
            return
        for i, fila in enumerate(filas, 1):
            titulo, artista = fila["Track name"], fila.get("Artist name", "")
            avisar(f"{i}/{len(filas)}: {titulo}")
            ventana.after(0, lambda v=(i - 1) / len(filas): barra.set(v))
            try:
                carpeta = destino / limpiar(fila.get("Playlist name") or "Importadas")
                carpeta.mkdir(parents=True, exist_ok=True)
                descargar_cancion(ytm, titulo, artista, carpeta)
            except Exception as e:
                fallos.append(f"{artista} - {titulo}: {e}")
            time.sleep(2)
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "fallos.txt").write_text("\n".join(fallos), encoding="utf-8")
        ventana.after(0, lambda: barra.set(1))
        avisar(f"Terminado. Fallos: {len(fallos)}")
    except Exception as e:
        avisar(f"Error: {e}")
    finally:
        ventana.after(0, lambda: btn_csv.configure(state="normal"))


ventana = ctk.CTk()
ventana.title("Spotify Local Downloader")
ventana.geometry("760x480")
ventana.configure(fg_color="#121212")

f_top = ctk.CTkFrame(ventana, fg_color="transparent")
f_top.pack(pady=(16, 10), padx=18, fill="x")

entrada = ctk.CTkEntry(f_top, placeholder_text="Busca canción o artista...", height=40,
                       corner_radius=20, fg_color="#242424", border_width=0, font=("Segoe UI", 13))
entrada.pack(side="left", fill="x", expand=True, padx=(0, 10))
entrada.bind("<Return>", buscar)

ctk.CTkButton(f_top, text="Buscar", command=buscar, height=40, width=100, corner_radius=20,
              fg_color="#1DB954", hover_color="#1ed760", text_color="black",
              font=("Segoe UI", 13, "bold")).pack(side="right")

# La barra inferior y el estado se colocan antes para que no queden cortados
estado = ctk.CTkLabel(ventana, text="Listo para buscar.", text_color="#b3b3b3", font=("Segoe UI", 11))
estado.pack(side="bottom", pady=(0, 10))

f_bot = ctk.CTkFrame(ventana, fg_color="transparent")
f_bot.pack(side="bottom", pady=(6, 8), padx=18, fill="x")

f_centro = ctk.CTkFrame(ventana, fg_color="transparent")
f_centro.pack(padx=18, pady=4, fill="both", expand=True)

frame_lista = ctk.CTkScrollableFrame(f_centro, fg_color="#181818", corner_radius=14)
frame_lista.pack(side="left", fill="both", expand=True, padx=(0, 12))

f_preview = ctk.CTkFrame(f_centro, fg_color="#181818", corner_radius=14, width=250)
f_preview.pack(side="right", fill="y")
f_preview.pack_propagate(False)

lbl_caratula = ctk.CTkLabel(f_preview, text="Sin carátula", width=165, height=165,
                            fg_color="#242424", corner_radius=12, text_color="#666666")
lbl_caratula.pack(pady=(18, 12))

lbl_titulo = ctk.CTkLabel(f_preview, text="Busca una canción", font=("Segoe UI", 14, "bold"), wraplength=220)
lbl_titulo.pack(padx=12)

lbl_artista = ctk.CTkLabel(f_preview, text="—", text_color="#b3b3b3", font=("Segoe UI", 12), wraplength=220)
lbl_artista.pack(padx=12, pady=(2, 0))

lbl_album = ctk.CTkLabel(f_preview, text="", text_color="#777777", font=("Segoe UI", 10), wraplength=220)
lbl_album.pack(padx=12, pady=(0, 12))

btn_descargar = ctk.CTkButton(f_preview, text="⬇ Descargar MP3", command=descargar, state="disabled",
                              height=38, corner_radius=19, fg_color="#1DB954", hover_color="#1ed760",
                              text_color="black", font=("Segoe UI", 13, "bold"))
btn_descargar.pack(padx=18, fill="x")

barra = ctk.CTkProgressBar(f_preview, height=6, corner_radius=3, progress_color="#1DB954", fg_color="#282828")
barra.pack(padx=18, pady=(10, 14), fill="x")
barra.set(0)

lbl_carpeta = ctk.CTkLabel(f_bot, text=f"📁 {carpeta_destino}", text_color="#888888", font=("Segoe UI", 11))
lbl_carpeta.pack(side="left")

ctk.CTkButton(f_bot, text="Cambiar carpeta", command=elegir_carpeta, height=28, width=120,
              corner_radius=14, fg_color="#242424", hover_color="#333333",
              font=("Segoe UI", 11)).pack(side="right")

btn_csv = ctk.CTkButton(f_bot, text="Importar CSV", command=importar_csv, height=28, width=120,
                        corner_radius=14, fg_color="#1DB954", hover_color="#1ed760", text_color="black")
btn_csv.pack(side="right", padx=(0, 8))

ventana.mainloop()