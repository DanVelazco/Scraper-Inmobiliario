"""
Scraper de listados de Zonaprop (portfolio project).

Selectores CSS confirmados manualmente inspeccionando el HTML real de
Zonaprop (contenido estático, no requiere JS/Playwright). Si en el futuro
se rediseña el sitio y el scraper deja de encontrar tarjetas, repetir
el proceso: inspeccionar un aviso con el navegador (F12) y actualizar los
atributos data-qa / clases en parsear_listado.

nota: se puede automatizar con cron
"""

import time
import random
import re
from datetime import datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup
import pandas as pd

from config import (
    BUSQUEDAS,
    MAX_PAGINAS,
    ESPERA_MIN_SEGUNDOS,
    ESPERA_MAX_SEGUNDOS,
    ARCHIVO_SALIDA,
    HEADERS,
)

BASE_URL = "https://www.zonaprop.com.ar"


def construir_url(tipo_propiedad: str, operacion: str, zona: str, pagina: int) -> str:
    """Arma URL de busqueda"""
    slug = f"{tipo_propiedad}-{operacion}-{zona}"
    if pagina == 1:
        return f"{BASE_URL}/{slug}.html"
    return f"{BASE_URL}/{slug}-pagina-{pagina}.html"


def pedir_pagina(url: str) -> str | None:
    """request"""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            return resp.text
        print(f"  [!] Status {resp.status_code} en {url}")
        return None
    except requests.RequestException as e:
        print(f"  [!] Error de conexión en {url}: {e}")
        return None


def parsear_listado(html: str, operacion: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    avisos = []

    tarjetas = soup.select("div[data-posting-type='PROPERTY'][data-id]")

    if not tarjetas:
        print("[!] No se encontraron avisos. "
            "Puede ser que el HTML venga vacío o que "
            "cambiaron los nombres de clase, revisar con F12 y corregir.")
        return avisos

    for tarjeta in tarjetas:
        aviso_id = tarjeta.get("data-id")
        url_relativa = tarjeta.get("data-to-posting")
        url_publicacion = f"{BASE_URL}{url_relativa.split('?')[0]}" if url_relativa else None
        precio_moneda = extraer_precio(tarjeta)
        ubicacion = extraer_texto(tarjeta, ['[data-qa="POSTING_CARD_LOCATION"]'])
        features_texto = extraer_texto(tarjeta, ['[data-qa="POSTING_CARD_FEATURES"]'])
        caracteristicas = extraer_caracteristicas(features_texto)

        avisos.append({
            "aviso_id": aviso_id,
            "fecha_scraping": datetime.now().strftime("%Y-%m-%d"),
            "operacion": operacion,
            "precio": precio_moneda.get("precio"),
            "moneda": precio_moneda.get("moneda"),
            "ubicacion": ubicacion,
            "m2_totales": caracteristicas["m2_totales"],
            "ambientes": caracteristicas["ambientes"],
            "dormitorios": caracteristicas["dormitorios"],
            "banos": caracteristicas["banos"],
            "cochera": caracteristicas["cochera"],
            "url_publicacion": url_publicacion,
            "detalle_original": features_texto, 
        })

    return avisos


def extraer_texto(tarjeta, selectores: list[str]) -> str | None:
    for sel in selectores:
        el = tarjeta.select_one(sel)
        if el:
            return el.get_text(strip=True)
    return None


def extraer_precio(tarjeta) -> dict:

    texto = extraer_texto(tarjeta, ['[data-qa="POSTING_CARD_PRICE"]'])
    if not texto:
        return {"precio": None, "moneda": None}

    match = re.search(r"(USD|U\$S|\$)\s*([\d.,]+)", texto)
    if not match:
        return {"precio": None, "moneda": None}

    moneda = "USD" if "USD" in match.group(1) or "U$S" in match.group(1) else "ARS"
    precio_limpio = match.group(2).replace(".", "").replace(",", "")
    return {"precio": precio_limpio, "moneda": moneda}


def extraer_caracteristicas(texto: str | None) -> dict:
    campos = {
        "m2_totales": None,
        "ambientes": None,
        "dormitorios": None,
        "banos": None,
        "cochera": None,
    }

    if not texto:
        return campos

    patrones = {
        "m2_totales": r"(\d+)\s*m[²2]",
        "ambientes": r"(\d+)\s*amb",
        "dormitorios": r"(\d+)\s*dorm",
        "banos": r"(\d+)\s*ba[ñn]o",
        "cochera": r"(\d+)\s*coch",
    }

    for campo, patron in patrones.items():
        match = re.search(patron, texto, re.IGNORECASE)
        if match:
            campos[campo] = int(match.group(1))

    return campos


def scrapear_busqueda(busqueda: dict) -> list[dict]:
    
    resultados = []
    for pagina in range(1, MAX_PAGINAS + 1):
        url = construir_url(
            busqueda["tipo_propiedad"], busqueda["operacion"], busqueda["zona"], pagina
        )
        print(f"Scrapeando: {url}")
        html = pedir_pagina(url)

        if html is None:
            break

        avisos = parsear_listado(html, busqueda["operacion"])
        if not avisos:
            print(f"  Sin resultados en pagina {pagina}, fin de la busqueda.")
            break

        resultados.extend(avisos)
        print(f"  {len(avisos)} avisos encontrados.")

        espera = random.uniform(ESPERA_MIN_SEGUNDOS, ESPERA_MAX_SEGUNDOS)
        time.sleep(espera)

    return resultados


def main():
    todos_los_resultados = []

    for busqueda in BUSQUEDAS:
        print(f"\n=== Búsqueda: {busqueda} ===")
        resultados = scrapear_busqueda(busqueda)
        todos_los_resultados.extend(resultados)

    if not todos_los_resultados:
        print("\nNo se extrajo ningún dato. Revisa los selectores CSS (comparar "
              "en parsear_listado) o si el sitio requiere Playwright (JS).")
        return

    df_nuevo = pd.DataFrame(todos_los_resultados)

    Path("resultados").mkdir(exist_ok=True)
    archivo = Path(ARCHIVO_SALIDA)

    if archivo.exists():
        df_historico = pd.read_csv(archivo)
        df_final = pd.concat([df_historico, df_nuevo], ignore_index=True)
    else:
        df_final = df_nuevo

    # Un mismo aviso puede seguir publicado varios días, eso podria
    # servir para trackear su historial de precio. Lo que NO queremos es
    # duplicar la misma fila si el script se corre dos veces el mismo día
    # por error, deduplicamos por (aviso_id, fecha_scraping), no solo por aviso_id.
    antes = len(df_final)
    df_final = df_final.drop_duplicates(subset=["aviso_id", "fecha_scraping"], keep="last")
    duplicados_removidos = antes - len(df_final)
    if duplicados_removidos > 0:
        print(f"  ({duplicados_removidos} filas duplicadas del mismo día removidas)")

    df_final.to_csv(archivo, index=False, encoding="utf-8-sig")
    print(f"\n✅ Listo. {len(df_nuevo)} avisos nuevos agregados "
          f"({len(df_final)} en total en el historial) -> {ARCHIVO_SALIDA}")


if __name__ == "__main__":
    main()