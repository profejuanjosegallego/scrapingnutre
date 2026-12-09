import requests

URL = "https://www.tiendanutresaencasa.com/api/catalog_system/pub/products/search"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0 Safari/537.36"}


def pesos(valor):
    return f"${valor:,.0f}".replace(",", ".")       # 12500 -> $12.500


respuesta = requests.get(URL, params={"ft": "noel", "_from": 0, "_to": 49},
                         headers=HEADERS, timeout=20)

print(f"{'Producto':45} {'Sin IVA':>10} {'IVA':>9} {'Con IVA':>10}")
print("-" * 77)
for p in respuesta.json():
    oferta = p["items"][0]["sellers"][0]["commertialOffer"]
    if not oferta["IsAvailable"]:
        continue                                     # saltar agotados (precio falso)
    nombre = " ".join(p["productName"].split())[:45]
    sin_iva = oferta["Price"]
    iva = oferta["Tax"]
    print(f"{nombre:45} {pesos(sin_iva):>10} {pesos(iva):>9} {pesos(sin_iva + iva):>10}")
