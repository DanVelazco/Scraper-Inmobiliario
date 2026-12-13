from pathlib import Path

# Search
BUSQUEDAS = [
    {"tipo_propiedad": "departamentos", "operacion": "alquiler", "zona": "palermo"},
    {"tipo_propiedad": "departamentos", "operacion": "venta", "zona": "palermo"},
]
MAX_PAGINAS = 5

# Rate limiting (seconds)
ESPERA_MIN_SEGUNDOS = 3
ESPERA_MAX_SEGUNDOS = 6

# Output
ARCHIVO_SALIDA = Path(__file__).parent / "resultados" / "zonaprop_listados.csv"

# Request headers
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-AR,es;q=0.9",
}
