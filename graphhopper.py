# Item 2 - Distancia entre una ciudad de Chile y una de Argentina con GraphHopper
import requests
import urllib.parse

KEY = "4e78be67-6dbf-4ae1-a68c-bbbe7bb81074"   # tu API key de GraphHopper

geo_url = "https://graphhopper.com/api/1/geocode?"
route_url = "https://graphhopper.com/api/1/route?"

transportes = {"1": ("car", "Auto"), "2": ("bike", "Bicicleta"), "3": ("foot", "A pie")}

def geocodificar(ciudad):
    url = geo_url + urllib.parse.urlencode({"q": ciudad, "limit": "1", "locale": "es", "key": KEY})
    r = requests.get(url)
    datos = r.json()
    if r.status_code == 200 and datos.get("hits"):
        h = datos["hits"][0]
        nombre = h["name"]
        if "state" in h: nombre += ", " + h["state"]
        if "country" in h: nombre += ", " + h["country"]
        return h["point"]["lat"], h["point"]["lng"], nombre
    print("No se encontró la ciudad:", ciudad, "-", datos.get("message", ""))
    return None

while True:
    print("\n========== GraphHopper: Chile - Argentina ==========")
    print("Medios de transporte: 1) Auto   2) Bicicleta   3) A pie")
    op = input("Elija el medio de transporte (v para salir): ").strip().lower()
    if op == "v":
        break
    if op not in transportes:
        print("Opción no válida, se usará Auto")
        op = "1"
    perfil, nombre_transporte = transportes[op]

    origen = input("Ciudad de Origen (v para salir): ").strip()
    if origen.lower() == "v":
        break
    destino = input("Ciudad de Destino (v para salir): ").strip()
    if destino.lower() == "v":
        break

    o = geocodificar(origen)
    d = geocodificar(destino)
    if not o or not d:
        continue

    params = urllib.parse.urlencode({"key": KEY, "profile": perfil, "locale": "es"})
    url = route_url + params + f"&point={o[0]},{o[1]}&point={d[0]},{d[1]}"
    r = requests.get(url)
    datos = r.json()
    if r.status_code != 200:
        print("Error:", datos.get("message"))
        continue

    ruta = datos["paths"][0]
    km = ruta["distance"] / 1000
    millas = km / 1.61
    seg = int(ruta["time"] / 1000)
    h, m, s = seg // 3600, (seg % 3600) // 60, seg % 60

    print("=" * 55)
    print(f"Desde: {o[2]}")
    print(f"Hasta: {d[2]}")
    print(f"Medio de transporte: {nombre_transporte}")
    print("=" * 55)
    print(f"Distancia en kilómetros: {km:.2f} km")
    print(f"Distancia en millas: {millas:.2f} millas")
    print(f"Duración del viaje: {h:02d}:{m:02d}:{s:02d}")
    print("=" * 55)
    print("Narrativa del viaje:")
    for paso in ruta["instructions"]:
        print(f"- {paso['text']} ({paso['distance'] / 1000:.2f} km)")
    print("=" * 55)

print("Programa finalizado.")