import pandas as pd
import matplotlib
matplotlib.use("Agg")                    # dibuja sin abrir ventanas
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.drawing.image import Image

df = pd.read_csv("productos_analizados.csv")
disponibles = df[df["disponible"]]
ROJO, GRIS = "#C8102E", "#9AA0A6"

# --- Gráfica 1: productos por línea (disponibles vs agotados) ---
tabla = df.groupby(["linea", "disponible"]).size().unstack(fill_value=0)
tabla = tabla.rename(columns={True: "Disponible", False: "Agotado"})
tabla = tabla.loc[tabla.sum(axis=1).sort_values().index]
ax = tabla[["Disponible", "Agotado"]].plot(kind="barh", stacked=True,
                                           color=[ROJO, GRIS], figsize=(8, 5))
ax.set_title("Productos por línea en la tienda")
ax.set_xlabel("Cantidad de productos")
ax.set_ylabel("")
ax.legend(title="")
plt.tight_layout()
plt.savefig("g1_productos_por_linea.png", dpi=120)
plt.close()

# --- Gráfica 2: precio promedio por línea ---
promedio = disponibles.groupby("linea")["precio"].mean().sort_values()
ax = promedio.plot(kind="barh", color=ROJO, figsize=(8, 5))
ax.set_title("Precio promedio por línea (solo disponibles)")
ax.set_xlabel("Pesos colombianos")
ax.set_ylabel("")
ax.set_xlim(0, promedio.max() * 1.18)   # espacio para las etiquetas
for i, valor in enumerate(promedio):
    ax.text(valor, i, f" ${valor:,.0f}".replace(",", "."), va="center")
plt.tight_layout()
plt.savefig("g2_precio_promedio.png", dpi=120)
plt.close()

# --- Gráfica 3: top 10 productos más caros ---
top = disponibles.nlargest(10, "precio").sort_values("precio")
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(top["producto"].str[:40], top["precio"], color=ROJO)
ax.set_title("Top 10 productos más caros")
ax.set_xlabel("Pesos colombianos")
plt.tight_layout()
plt.savefig("g3_top10_caros.png", dpi=120)
plt.close()

# --- Gráfica 4: distribución de precios ---
fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(disponibles["precio"], bins=10, color=ROJO, edgecolor="white")
ax.set_title("¿Cuánto cuestan los productos Noel?")
ax.set_xlabel("Precio (COP)")
ax.set_ylabel("Cantidad de productos")
plt.tight_layout()
plt.savefig("g4_distribucion_precios.png", dpi=120)
plt.close()

print("4 gráficas guardadas como PNG")

# --- Pegar las gráficas dentro del Excel en una hoja nueva ---
wb = load_workbook("reporte_noel.xlsx")
if "Graficas" in wb.sheetnames:
    del wb["Graficas"]
hoja = wb.create_sheet("Graficas", 0)     # 0 = ponerla de primera
posiciones = {"g1_productos_por_linea.png": "A1", "g2_precio_promedio.png": "M1",
              "g3_top10_caros.png": "A28", "g4_distribucion_precios.png": "M28"}
for archivo, celda in posiciones.items():
    img = Image(archivo)
    img.width, img.height = img.width * 0.75, img.height * 0.75
    hoja.add_image(img, celda)
wb.save("reporte_noel.xlsx")
print("Gráficas insertadas en la hoja 'Graficas' de reporte_noel.xlsx")
