"""
Configuración scraper Zonaprop.
Parametros de busqueda.
"""


# Formato de URL de Zonaprop: https://www.zonaprop.com.ar/{tipo}-{operacion}-{zona}.html
# Ej. tipo: departamentos, casas, ph
# Ej.operacion: alquiler, venta
# Ej. zona: palermo, belgrano, capital-federal (sin espacios, con guiones)

BUSQUEDAS = [
    {"tipo_propiedad": "departamentos", "operacion": "alquiler", "zona": "palermo"},
    {"tipo_propiedad": "departamentos", "operacion": "venta", "zona": "palermo"},
]

# --- Límite de páginas ---
# El robots.txt de Zonaprop permite crawlear hasta la página 5 de resultados
MAX_PAGINAS = 5

# --- Rate limiting ---
# Segundos de espera entre cada request (rango aleatorio)
ESPERA_MIN_SEGUNDOS = 3
ESPERA_MAX_SEGUNDOS = 6

# --- Salida ---
ARCHIVO_SALIDA = "resultados/zonaprop_listados.csv"

# --- Headers ---
# User-Agent identificando un navegador real
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-AR,es;q=0.9",
}