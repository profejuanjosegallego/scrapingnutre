import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

df = pd.read_csv("productos_analizados.csv")
catalogo = pd.read_csv("catalogo_noel.csv")
ARCHIVO = "reporte_noel.xlsx"

# --- Tablas que irán en cada hoja ---
disponibles = df[df["disponible"]]

resumen = df.groupby("linea").agg(
    productos=("producto", "count"),
    disponibles=("disponible", "sum"),
    precio_min=("precio", "min"),
    precio_promedio=("precio", "mean"),
    precio_max=("precio", "max"),
).round(0).reset_index().sort_values("productos", ascending=False)

top10 = disponibles.nlargest(10, "precio")[["producto", "marca", "linea", "precio"]]
agotados = df[~df["disponible"]][["producto", "marca", "linea", "url"]]

# --- 1) Escribir varias hojas con pandas ---
with pd.ExcelWriter(ARCHIVO, engine="openpyxl") as writer:
    resumen.to_excel(writer, sheet_name="Resumen", index=False)
    df.to_excel(writer, sheet_name="Productos tienda", index=False)
    top10.to_excel(writer, sheet_name="Top 10 caros", index=False)
    agotados.to_excel(writer, sheet_name="Agotados", index=False)
    catalogo.to_excel(writer, sheet_name="Catalogo web", index=False)

# --- 2) Darle formato profesional con openpyxl ---
wb = load_workbook(ARCHIVO)
ROJO_NOEL = "C8102E"

for hoja in wb.worksheets:
    # Encabezado: fondo rojo, letra blanca y negrita
    for celda in hoja[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=ROJO_NOEL)
        celda.alignment = Alignment(horizontal="center")

    # Ancho de columnas según el texto más largo (máximo 60)
    for columna in hoja.columns:
        largo = max(len(str(c.value)) if c.value is not None else 0 for c in columna)
        hoja.column_dimensions[columna[0].column_letter].width = min(largo + 2, 60)

    # Formato de pesos en columnas de precio
    for celda in hoja[1]:
        if celda.value and str(celda.value).startswith(("precio", "iva")):
            for fila in hoja.iter_rows(min_row=2, min_col=celda.column, max_col=celda.column):
                fila[0].number_format = '"$"#,##0'

    hoja.freeze_panes = "A2"              # fijar la fila de encabezados
    hoja.auto_filter.ref = hoja.dimensions  # filtros en cada columna

wb.save(ARCHIVO)
print("Reporte creado:", ARCHIVO)
print("Hojas:", wb.sheetnames)
