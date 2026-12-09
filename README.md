# Web scraping y automatización con Python: productos Noel

Tutorial de 90 minutos, paso a paso, para estudiantes.

**Ver el tutorial:** https://profejuanjosegallego.github.io/scrapingnutre/

Durante la clase se construye un robot que:

1. Extrae el catálogo de noel.com.co con `requests` y `BeautifulSoup`.
2. Consulta los precios en la API pública de la tienda oficial.
3. Limpia y analiza los datos con `pandas`.
4. Genera un reporte de Excel con formato y gráficas (`openpyxl` y `matplotlib`).
5. Se ejecuta solo cada día y detecta cambios de precio.

La carpeta `codigo/` tiene los scripts de cada paso, ya probados.

```
pip install requests beautifulsoup4 pandas openpyxl matplotlib
python codigo/noel_bot.py
```

Material educativo. Los datos pertenecen a sus dueños.
