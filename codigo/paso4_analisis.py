import pandas as pd

df = pd.read_csv("precios_tienda.csv")
catalogo = pd.read_csv("catalogo_noel.csv")

# 1) Limpieza: la tienda pone precios "de relleno" (500.000) a lo agotado
print("Precio máximo ANTES de limpiar:", df["precio"].max())
columnas_precio = ["precio", "precio_sin_iva", "iva", "precio_lista_sin_iva"]
df.loc[~df["disponible"], columnas_precio] = None
print("Precio máximo DESPUÉS de limpiar:", df["precio"].max())


# 2) Nueva columna: línea de producto (según palabras del nombre)
def detectar_linea(nombre):
    n = nombre.lower()
    if "saltín" in n or "saltin" in n:
        return "Saltín"
    if "navidad" in n:
        return "Navidad"
    if "wafer" in n:
        return "Wafer"
    if "sultana" in n:
        return "Sultana"
    if "festival" in n:
        return "Festival"
    return "Otras"


df["linea"] = df["producto"].apply(detectar_linea)
catalogo["linea"] = catalogo["producto"].apply(detectar_linea)

# 3) Descuento y rango de precio
df["descuento_%"] = ((df["precio_lista_sin_iva"] - df["precio_sin_iva"])
                     / df["precio_lista_sin_iva"] * 100).round(1)
df["rango_precio"] = pd.cut(
    df["precio"],
    bins=[0, 5000, 10000, 20000, float("inf")],
    labels=["Menos de $5.000", "$5.000 - $10.000", "$10.000 - $20.000", "Más de $20.000"],
)

# 4) Preguntas de negocio
print("\n¿Cuántos productos hay disponibles?")
print(df["disponible"].value_counts())

print("\nResumen por línea:")
resumen = df.groupby("linea").agg(
    productos=("producto", "count"),
    disponibles=("disponible", "sum"),
    precio_min=("precio", "min"),
    precio_promedio=("precio", "mean"),
    precio_max=("precio", "max"),
).round(0).sort_values("productos", ascending=False)
print(resumen)

print("\nTop 5 más caros (disponibles):")
print(df.nlargest(5, "precio")[["producto", "precio"]])

print("\nTop 5 más baratos (disponibles):")
print(df.nsmallest(5, "precio")[["producto", "precio"]])

print("\nCatálogo web vs tienda (productos por línea):")
comparacion = pd.DataFrame({
    "en_sitio_web": catalogo["linea"].value_counts(),
    "en_tienda": df["linea"].value_counts(),
}).fillna(0).astype(int)
print(comparacion)

df.to_csv("productos_analizados.csv", index=False, encoding="utf-8-sig")
print("\nGuardado: productos_analizados.csv")
