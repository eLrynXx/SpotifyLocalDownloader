import tkinter as tk
import threading
from ytmusicapi import YTMusic

ytm = YTMusic()
resultados = []

def buscar():
    texto = entrada.get().strip()
    if not texto:
        return
    estado.config(text="Buscando...")
    def tarea():
        global resultados
        resultados = ytm.search(texto, filter="songs")[:5]
        ventana.after(0, mostrar_resultados)
    threading.Thread(target=tarea, daemon=True).start()

def mostrar_resultados():
    lista.delete(0, tk.END)
    for c in resultados:
        lista.insert(tk.END, f"{c['artists'][0]['name']} - {c['title']}")
    estado.config(text="Elige una canción de la lista." if resultados else "Sin resultados.")

ventana = tk.Tk()
ventana.title("Spotify Local Downloader")
ventana.geometry("500x340")
ventana.configure(bg="#121212")

frame = tk.Frame(ventana, bg="#121212")
frame.pack(pady=15, padx=15, fill="x")

entrada = tk.Entry(frame, font=("Segoe UI", 11), bg="#282828", fg="white", insertbackground="white", relief="flat")
entrada.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))
entrada.bind("<Return>", lambda e: buscar())

tk.Button(frame, text="Buscar", command=buscar, bg="#1DB954", fg="black", font=("Segoe UI", 10, "bold"), relief="flat", padx=14).pack(side="right", ipady=4)

lista = tk.Listbox(ventana, font=("Segoe UI", 10), bg="#181818", fg="white", selectbackground="#1DB954", selectforeground="black", relief="flat", height=8)
lista.pack(padx=15, fill="both", expand=True)

estado = tk.Label(ventana, text="Escribe un tema y pulsa Buscar.", bg="#121212", fg="#b3b3b3", font=("Segoe UI", 9))
estado.pack(pady=10)

ventana.mainloop()