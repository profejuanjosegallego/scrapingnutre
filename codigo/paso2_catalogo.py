import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "es-CO,es;q=0.9",
}
BASE = "https://noel.com.co"


def descargar(url):
    # Descarga una página y la devuelve lista para buscar con BeautifulSoup
    respuesta = requests.get(url, headers=HEADERS, timeout=20)
    respuesta.raise_for_status()          # si hay error (403, 404...) se detiene
    return BeautifulSoup(respuesta.text, "html.parser")


# 1) Buscar los enlaces de las categorías en /productos/
sopa = descargar(BASE + "/productos/")
categorias = []
for a in sopa.find_all("a", href=True):
    href = a["href"]
    if href.startswith(BASE + "/productos/noel-") and href not in categorias:
        categorias.append(href)

print("Categorías encontradas:", len(categorias))
for c in categorias:
    print("  ", c)

# 2) Entrar a cada categoría y sacar los productos
productos = []
for url_categoria in categorias:
    sopa = descargar(url_categoria)
    nombre_categoria = sopa.find("h1").get_text(strip=True)

    for tarjeta in sopa.select("article.info-marca"):
        nombre = tarjeta.find("h2").get_text(strip=True)
        imagen = tarjeta.find("img")["src"] if tarjeta.find("img") else ""
        productos.append({
            "categoria": nombre_categoria,
            "producto": nombre,
            "id_web": tarjeta.get("data-post-id"),
            "imagen": imagen,
        })

    print(f"{nombre_categoria}: {len(sopa.select('article.info-marca'))} productos")
    time.sleep(1)   # pausa de cortesía: no saturar el servidor

# 3) Guardar en CSV
df = pd.DataFrame(productos)
df.to_csv("catalogo_noel.csv", index=False, encoding="utf-8-sig")
print("\nTotal:", len(df), "productos guardados en catalogo_noel.csv")
print(df[["categoria", "producto"]])
