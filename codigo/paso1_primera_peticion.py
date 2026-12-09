import requests

URL = "https://noel.com.co/productos/"

# Intento 1: sin identificarnos como navegador
r1 = requests.get(URL, timeout=20)
print("Sin User-Agent  ->", r1.status_code)

# Intento 2: con cabeceras de un navegador normal
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "es-CO,es;q=0.9",
}
r2 = requests.get(URL, headers=HEADERS, timeout=20)
print("Con User-Agent  ->", r2.status_code)
print("Tamaño del HTML ->", len(r2.text), "caracteres")
print(r2.text[:300])
