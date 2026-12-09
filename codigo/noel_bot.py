# NOEL BOT - Automatización completa
# Descarga catálogo + precios, analiza, crea Excel con gráficas
# y guarda un historial para ver cambios de precio entre días.
# Ejecuta:  python noel_bot.py
import os
import time
from datetime import datetime

import requests
import pandas as pd
from bs4 import BeautifulSoup
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.drawing.image import Image

# ---------------- CONFIGURACIÓN ----------------
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "es-CO,es;q=0.9",
}
BASE = "https://noel.com.co"
API = "https://www.tiendanutresaencasa.com/api/catalog_system/pub/products/search"
CARPETA = os.path.dirname(os.path.abspath(__file__))   # carpeta del script
SALIDA = os.path.join(CARPETA, "reportes")
HISTORIAL = os.path.join(CARPETA, "historial_precios.csv")
ROJO, GRIS = "#C8102E", "#9AA0A6"
HOY = datetime.now()


def log(mensaje):
    print(f"[{datetime.now():%H:%M:%S}] {mensaje}")


# ---------------- 1. EXTRAER ----------------
def scrapear_catalogo():
    sopa = BeautifulSoup(requests.get(BASE + "/productos/", headers=HEADERS, timeout=20).text,
                         "html.parser")
    categorias = []
    for a in sopa.find_all("a", href=True):
        if a["href"].startswith(BASE + "/productos/noel-") and a["href"] not in categorias:
            categorias.append(a["href"])

    productos = []
    for url in categorias:
        respuesta = requests.get(url, headers=HEADERS, timeout=20)
        respuesta.raise_for_status()
        sopa = BeautifulSoup(respuesta.text, "html.parser")
        categoria = sopa.find("h1").get_text(strip=True)
        for tarjeta in sopa.select("article.info-marca"):
            productos.append({"categoria": categoria,
                              "producto": tarjeta.find("h2").get_text(strip=True)})
        time.sleep(1)
    return pd.DataFrame(productos)


def descargar_precios():
    filas, desde = [], 0
    while True:
        datos = requests.get(API, headers=HEADERS, timeout=20,
                             params={"ft": "noel", "_from": desde, "_to": desde + 49}).json()
        if not datos:
            break
        for p in datos:
            oferta = p["items"][0]["sellers"][0]["commertialOffer"]
            filas.append({
                "id": p["productId"],
                "producto": " ".join(p["productName"].split()),
                "marca": p["brand"],
                "precio_sin_iva": oferta["Price"],      # la API da el precio sin IVA
                "iva": oferta["Tax"],
                "precio": oferta["Price"] + oferta["Tax"],
                "precio_lista_sin_iva": oferta["ListPrice"],
                "disponible": oferta["IsAvailable"],
                "url": p["link"],
            })
        desde += 50
        time.sleep(1)
    return pd.DataFrame(filas)


# ---------------- 2. TRANSFORMAR ----------------
def detectar_linea(nombre):
    n = nombre.lower()
    for palabra, linea in [("saltín", "Saltín"), ("saltin", "Saltín"), ("navidad", "Navidad"),
                           ("wafer", "Wafer"), ("sultana", "Sultana"), ("festival", "Festival")]:
        if palabra in n:
            return linea
    return "Otras"


def analizar(df):
    df.loc[~df["disponible"], ["precio", "precio_sin_iva", "iva", "precio_lista_sin_iva"]] = None
    df["linea"] = df["producto"].apply(detectar_linea)
    df["descuento_%"] = ((df["precio_lista_sin_iva"] - df["precio_sin_iva"])
                         / df["precio_lista_sin_iva"] * 100).round(1)
    resumen = df.groupby("linea").agg(
        productos=("producto", "count"),
        disponibles=("disponible", "sum"),
        precio_min=("precio", "min"),
        precio_promedio=("precio", "mean"),
        precio_max=("precio", "max"),
    ).round(0).reset_index().sort_values("productos", ascending=False)
    return df, resumen


def comparar_con_historial(df):
    # Guarda los precios de hoy y devuelve los productos cuyo precio cambió
    hoy = df[["id", "producto", "precio"]].copy()
    hoy["fecha"] = HOY.strftime("%Y-%m-%d %H:%M")

    cambios = pd.DataFrame()
    if os.path.exists(HISTORIAL):
        historial = pd.read_csv(HISTORIAL, dtype={"id": str})
        ultima_fecha = historial["fecha"].max()
        anterior = historial[historial["fecha"] == ultima_fecha][["id", "precio"]]
        cruce = hoy.merge(anterior, on="id", suffixes=("_hoy", "_antes"))
        cambios = cruce[cruce["precio_hoy"] != cruce["precio_antes"]].dropna(
            subset=["precio_hoy", "precio_antes"])
        cambios = cambios.assign(variacion=cambios["precio_hoy"] - cambios["precio_antes"])
        log(f"Comparado con la ejecución del {ultima_fecha}: {len(cambios)} precios cambiaron")
    else:
        log("Primera ejecución: se crea el historial")

    hoy.to_csv(HISTORIAL, mode="a", index=False, header=not os.path.exists(HISTORIAL),
               encoding="utf-8")
    return cambios


# ---------------- 3. CARGAR (Excel + gráficas) ----------------
def crear_graficas(df):
    disp = df[df["disponible"]]
    archivos = []

    tabla = df.groupby(["linea", "disponible"]).size().unstack(fill_value=0)
    tabla = tabla.rename(columns={True: "Disponible", False: "Agotado"})
    tabla = tabla.reindex(columns=["Disponible", "Agotado"], fill_value=0)
    tabla = tabla.loc[tabla.sum(axis=1).sort_values().index]
    ax = tabla.plot(kind="barh", stacked=True, color=[ROJO, GRIS], figsize=(8, 5))
    ax.set_title("Productos por línea"); ax.set_ylabel(""); ax.legend(title="")
    archivos.append(guardar_grafica("g1_lineas.png"))

    promedio = disp.groupby("linea")["precio"].mean().sort_values()
    ax = promedio.plot(kind="barh", color=ROJO, figsize=(8, 5))
    ax.set_title("Precio promedio por línea"); ax.set_ylabel("")
    ax.set_xlim(0, promedio.max() * 1.18)
    for i, v in enumerate(promedio):
        ax.text(v, i, f" ${v:,.0f}".replace(",", "."), va="center")
    archivos.append(guardar_grafica("g2_promedio.png"))

    top = disp.nlargest(10, "precio").sort_values("precio")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top["producto"].str[:40], top["precio"], color=ROJO)
    ax.set_title("Top 10 más caros")
    archivos.append(guardar_grafica("g3_top10.png"))

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(disp["precio"], bins=10, color=ROJO, edgecolor="white")
    ax.set_title("Distribución de precios"); ax.set_xlabel("COP")
    archivos.append(guardar_grafica("g4_distribucion.png"))
    return archivos


def guardar_grafica(nombre):
    ruta = os.path.join(SALIDA, nombre)
    plt.tight_layout()
    plt.savefig(ruta, dpi=120)
    plt.close("all")
    return ruta


def crear_excel(df, resumen, catalogo, cambios, graficas):
    ruta = os.path.join(SALIDA, f"reporte_noel_{HOY:%Y-%m-%d_%H%M}.xlsx")
    with pd.ExcelWriter(ruta, engine="openpyxl") as w:
        resumen.to_excel(w, sheet_name="Resumen", index=False)
        df.to_excel(w, sheet_name="Productos tienda", index=False)
        df[df["disponible"]].nlargest(10, "precio")[["producto", "linea", "precio"]] \
            .to_excel(w, sheet_name="Top 10 caros", index=False)
        df[~df["disponible"]][["producto", "linea", "url"]] \
            .to_excel(w, sheet_name="Agotados", index=False)
        catalogo.to_excel(w, sheet_name="Catalogo web", index=False)
        (cambios if not cambios.empty else pd.DataFrame({"mensaje": ["Sin cambios de precio"]})) \
            .to_excel(w, sheet_name="Cambios de precio", index=False)

    wb = load_workbook(ruta)
    for hoja in wb.worksheets:
        for c in hoja[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=ROJO[1:])
            c.alignment = Alignment(horizontal="center")
        for col in hoja.columns:
            largo = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            hoja.column_dimensions[col[0].column_letter].width = min(largo + 2, 60)
        for c in hoja[1]:
            if c.value and str(c.value).startswith(("precio", "iva", "variacion")):
                for fila in hoja.iter_rows(min_row=2, min_col=c.column, max_col=c.column):
                    fila[0].number_format = '"$"#,##0'
        hoja.freeze_panes = "A2"
        hoja.auto_filter.ref = hoja.dimensions

    hoja = wb.create_sheet("Graficas", 0)
    for ruta_img, celda in zip(graficas, ["A1", "M1", "A28", "M28"]):
        img = Image(ruta_img)
        img.width, img.height = img.width * 0.75, img.height * 0.75
        hoja.add_image(img, celda)
    wb.save(ruta)
    return ruta


# ---------------- PROGRAMA PRINCIPAL ----------------
def main():
    os.makedirs(SALIDA, exist_ok=True)
    log("1/5 Scrapeando catálogo de noel.com.co ...")
    catalogo = scrapear_catalogo()
    log(f"     {len(catalogo)} productos en el sitio web")

    log("2/5 Descargando precios de la tienda ...")
    df = descargar_precios()
    log(f"     {len(df)} productos con precio")

    log("3/5 Analizando ...")
    df, resumen = analizar(df)
    cambios = comparar_con_historial(df)

    log("4/5 Creando gráficas ...")
    graficas = crear_graficas(df)

    log("5/5 Creando Excel ...")
    ruta = crear_excel(df, resumen, catalogo, cambios, graficas)
    log(f"LISTO -> {ruta}")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as error:
        log(f"ERROR de conexión: {error}")
