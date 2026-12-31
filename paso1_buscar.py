from ytmusicapi import YTMusic

ytm = YTMusic()
busqueda = input("¿Qué canción quieres buscar?: ")
resultados = ytm.search(busqueda, filter="songs", limit=3)

for i, cancion in enumerate(resultados, 1):
    titulo = cancion["title"]
    artista = cancion["artists"][0]["name"]
    video_id = cancion.get("videoId")
    caratula = cancion["thumbnails"][-1]["url"]
    print(f"{i}. {artista} - {titulo} | ID: {video_id}")
    print(f"   Portada: {caratula}\n")