import csv
import re
import shutil
import threading
import unicodedata
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from mutagen.id3 import APIC, ID3, TALB, TIT2, TPE1, ID3NoHeaderError

SALIDA = "Organized_Playlists"

T = {
    "es": {"csv": "Importar CSV", "folder": "Elegir carpeta de música", "run": "Organizar",
           "start": "Importa un CSV y elige tu carpeta.", "nocsv": "Sin CSV", "nofolder": "Sin carpeta",
           "bad": "El CSV está vacío o no tiene la columna 'Track name'.",
           "work": "Organizando {i}/{n}...", "scan": "Analizando tu música...",
           "done": "Listo: {ok} organizadas, {miss} faltan.", "error": "Error: {e}",
           "missing": "Canciones que faltan"},
    "en": {"csv": "Import CSV", "folder": "Choose music folder", "run": "Organize",
           "start": "Import a CSV and choose your folder.", "nocsv": "No CSV", "nofolder": "No folder",
           "bad": "The CSV is empty or has no 'Track name' column.",
           "work": "Organizing {i}/{n}...", "scan": "Scanning your music...",
           "done": "Done: {ok} organized, {miss} missing.", "error": "Error: {e}",
           "missing": "Missing songs"},
}


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto.casefold())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[\(\[]\s*(feat|ft)\b.*?[\)\]]", "", texto)
    return " ".join(re.sub(r"[\W_]+", " ", texto).split())


def limpiar(texto):
    return re.sub(r'[<>:"/\\|?*]', "_", texto).strip(" .")[:150] or "sin_nombre"


def indexar(carpeta):
    indice = []
    for ruta in carpeta.rglob("*.mp3"):
        if SALIDA in ruta.parts:
            continue
        try:
            tags = ID3(ruta)
        except Exception:
            tags = {}
        titulo = normalizar(str(tags.get("TIT2", "")))
        artista = normalizar(str(tags.get("TPE1", "")))
        indice.append((ruta, titulo, artista, normalizar(ruta.stem)))
    return indice


def emparejar(indice, titulo, artista):
    t = normalizar(titulo)
    a = normalizar(artista.split(",")[0])
    if not t:
        return None
    for ruta, tit, art, _ in indice:
        if tit == t and (not a or f" {a} " in f" {art} "):
            return ruta
    for ruta, _, _, nombre in indice:
        if nombre in (f"{a} {t}".strip(), f"{t} {a}".strip()):
            return ruta
    return None


def etiquetar(destino, origen, fila):
    try:
        tags = ID3(destino)
    except ID3NoHeaderError:
        tags = ID3()
    for marco, columna in ((TIT2, "Track name"), (TPE1, "Artist name"), (TALB, "Album")):
        if fila.get(columna):
            tags.setall(marco.__name__, [marco(encoding=1, text=fila[columna])])
    if not tags.getall("APIC"):
        for nombre in ("cover.jpg", "folder.jpg"):
            imagen = origen.parent / nombre
            if imagen.exists():
                tags.add(APIC(encoding=1, mime="image/jpeg", type=3, desc="Cover",
                              data=imagen.read_bytes()))
                break
    tags.save(destino, v2_version=3)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Local Music Organizer")
        self.geometry("560x380")
        self.idioma = "es"
        self.filas = []
        self.carpeta = None
        self.estado = ("start", {})

        self.selector = ctk.CTkSegmentedButton(self, values=["ES", "EN"], command=self.cambiar_idioma)
        self.selector.set("ES")
        self.selector.pack(anchor="e", padx=16, pady=12)

        self.btn_csv = ctk.CTkButton(self, command=self.importar)
        self.btn_csv.pack(pady=(10, 2))
        self.lbl_csv = ctk.CTkLabel(self, text="")
        self.lbl_csv.pack()
        self.btn_folder = ctk.CTkButton(self, command=self.elegir)
        self.btn_folder.pack(pady=(12, 2))
        self.lbl_folder = ctk.CTkLabel(self, text="", wraplength=520)
        self.lbl_folder.pack()
        self.btn_run = ctk.CTkButton(self, command=self.organizar, fg_color="#1DB954",
                                     text_color="black", hover_color="#1ed760")
        self.btn_run.pack(pady=16)
        self.barra = ctk.CTkProgressBar(self, width=420, progress_color="#1DB954")
        self.barra.set(0)
        self.barra.pack()
        self.lbl_estado = ctk.CTkLabel(self, text="", wraplength=520)
        self.lbl_estado.pack(pady=10)
        self.pintar()

    def t(self, clave, **datos):
        return T[self.idioma][clave].format(**datos)

    def pintar(self):
        self.btn_csv.configure(text=self.t("csv"))
        self.btn_folder.configure(text=self.t("folder"))
        self.btn_run.configure(text=self.t("run"))
        self.lbl_csv.configure(text=f"{len(self.filas)} ♫" if self.filas else self.t("nocsv"))
        self.lbl_folder.configure(text=str(self.carpeta) if self.carpeta else self.t("nofolder"))
        clave, datos = self.estado
        self.lbl_estado.configure(text=self.t(clave, **datos))

    def avisar(self, clave, **datos):
        self.estado = (clave, datos)
        self.pintar()

    def cambiar_idioma(self, valor):
        self.idioma = valor.lower()
        self.pintar()

    def importar(self):
        ruta = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not ruta:
            return
        try:
            with open(ruta, encoding="utf-8-sig", newline="") as f:
                self.filas = [x for x in csv.DictReader(f) if x.get("Track name")]
            self.avisar("start" if self.filas else "bad")
        except Exception as e:
            self.avisar("error", e=e)

    def elegir(self):
        ruta = filedialog.askdirectory()
        if ruta:
            self.carpeta = Path(ruta)
            self.pintar()

    def bloquear(self, estado):
        for boton in (self.btn_csv, self.btn_folder, self.btn_run):
            boton.configure(state=estado)

    def organizar(self):
        if not self.filas or not self.carpeta:
            self.avisar("start")
            return
        self.bloquear("disabled")
        self.barra.set(0)
        self.avisar("scan")
        threading.Thread(target=self.trabajar, daemon=True).start()

    def trabajar(self):
        try:
            indice = indexar(self.carpeta)
            faltan, total = [], len(self.filas)
            for i, fila in enumerate(self.filas, 1):
                artista = fila.get("Artist name", "")
                origen = emparejar(indice, fila["Track name"], artista)
                if origen:
                    destino = self.carpeta / SALIDA / limpiar(fila.get("Playlist name") or "Playlist")
                    destino.mkdir(parents=True, exist_ok=True)
                    copia = destino / origen.name
                    shutil.copy2(origen, copia)
                    etiquetar(copia, origen, fila)
                else:
                    faltan.append(f"{artista} - {fila['Track name']}")
                self.after(0, lambda i=i: (self.barra.set(i / total), self.avisar("work", i=i, n=total)))
            salida = self.carpeta / SALIDA
            salida.mkdir(exist_ok=True)
            (salida / "missing.txt").write_text(
                self.t("missing") + "\n\n" + "\n".join(faltan), encoding="utf-8")
            self.after(0, lambda: self.avisar("done", ok=total - len(faltan), miss=len(faltan)))
        except Exception as err:
            self.after(0, lambda e=err: self.avisar("error", e=e))
        finally:
            self.after(0, lambda: self.bloquear("normal"))


if __name__ == "__main__":
    App().mainloop()