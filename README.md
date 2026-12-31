# 🎵 SpotifyLocalDownloader

![Windows](https://img.shields.io/badge/Windows-0078D6?logo=windows&logoColor=white)

[Español](#español) | [English](#english)

## Español

### 📦 Descarga e instalación
1. Ve a la sección **Releases** de este repositorio y descarga **`SpotifyLocalDownloader-Windows.zip`**.
2. Descomprime todo el contenido del `.zip` en una carpeta.
3. Abre **`SpotifyLocalDownloader.exe`** *(importante: mantén la carpeta `_internal` siempre junto al `.exe`)*.

*(Si prefieres ejecutarlo desde código fuente: requiere Python 3.11+ y FFmpeg, instala con `pip install -r requirements.txt` y ejecuta `python SpotifyLocalDownloader.py`).*

### ✨ Funciones
| Función | Detalle |
|---|---|
| Buscar | Por artista y canción en YouTube Music, con 5 resultados |
| Vista previa | Carátula, título, artista y álbum |
| Descargar MP3 | 320 kbps con etiquetas ID3v2.3 y carátula HD |
| Importar CSV | Descarga la lista en una carpeta por playlist. Fallos en `fallos.txt` |
| Carpeta | Se puede cambiar y se recuerda automáticamente |
| Idioma | Español e inglés (**ES / EN**) |

### 🚀 Uso
- **Una canción:** escribe artista y canción, pulsa **Buscar**, elige un resultado y pulsa **Descargar MP3**.
- **Una lista:** pulsa **Importar CSV** y elige el archivo.

El CSV usa las columnas `Track name`, `Artist name` y `Playlist name`.

### 🎧 Archivos locales en Spotify
1. Abre **Spotify** > **Configuración** y activa **Archivos locales**.
2. Desactiva **Descargas** y **Música**.
3. Pulsa **Añadir una fuente** y elige tu carpeta de salida *(por defecto `C:\MotivosDeWorks\SpotifyLocal`)*.

---

## English

### 📦 Download & Setup
1. Go to the **Releases** section of this repository and download **`SpotifyLocalDownloader-Windows.zip`**.
2. Extract the entire `.zip` archive into a folder.
3. Run **`SpotifyLocalDownloader.exe`** *(important: always keep the `_internal` folder in the same directory as the `.exe`)*.

*(Optional, from source: requires Python 3.11+ and FFmpeg, run `pip install -r requirements.txt` and `python SpotifyLocalDownloader.py`).*

### ✨ Features
| Feature | Details |
|---|---|
| Search | By artist and song on YouTube Music, with 5 results |
| Preview | Cover art, title, artist and album |
| Download MP3 | 320 kbps with ID3v2.3 tags and HD cover art |
| Import CSV | Downloads the list into one folder per playlist. Errors go to `fallos.txt` |
| Folder | Can be changed and is remembered automatically |
| Language | Spanish and English (**ES / EN**) |

### 🚀 Usage
The app supports both Spanish and English (**ES / EN** selector at the top).

- **Single song:** type artist and song, click **Search** (or **Buscar**), pick a result and click **Download MP3**.
- **A list:** click **Import CSV** and choose the file.

The CSV uses the columns `Track name`, `Artist name` and `Playlist name`.

### 🎧 Spotify Local Files
1. Open **Spotify** > **Settings** and turn on **Local Files**.
2. Turn off **Downloads** and **Music**.
3. Click **Add a source** and select your output folder *(default `C:\MotivosDeWorks\SpotifyLocal`)*.