import time
import requests
import pandas as pd

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
}
API = "https://www.tiendanutresaencasa.com/api/catalog_system/pub/products/search"

filas = []
desde = 0
TAMANO_PAGINA = 50          # la API entrega máximo 50 productos por página

while True:
    parametros = {"ft": "noel", "_from": desde, "_to": desde + TAMANO_PAGINA - 1}
    respuesta = requests.get(API, params=parametros, headers=HEADERS, timeout=20)
    datos = respuesta.json()          # ¡la respuesta ya viene en JSON!

    if not datos:                     # página vacía = ya no hay más productos
        break

    for p in datos:
        item = p["items"][0]
        oferta = item["sellers"][0]["commertialOffer"]
        filas.append({
            "id": p["productId"],
            "producto": " ".join(p["productName"].split()),  # quita espacios dobles
            "marca": p["brand"],
            "categoria_tienda": p["categories"][0].strip("/"),
            # OJO: la API da el precio SIN IVA (Price) y el IVA aparte (Tax)
            "precio_sin_iva": oferta["Price"],
            "iva": oferta["Tax"],
            "precio": oferta["Price"] + oferta["Tax"],   # lo que paga el cliente
            "precio_lista_sin_iva": oferta["ListPrice"],
            "disponible": oferta["IsAvailable"],
            "unidades_stock": oferta["AvailableQuantity"],
            "url": p["link"],
        })

    print(f"Página desde {desde}: {len(datos)} productos")
    desde += TAMANO_PAGINA
    time.sleep(1)

df = pd.DataFrame(filas)
df.to_csv("precios_tienda.csv", index=False, encoding="utf-8-sig")
print("\nTotal:", len(df), "productos guardados en precios_tienda.csv")
print(df[["producto", "marca", "precio", "disponible"]].head(10))
