# Zonaprop Scraper — Proyecto de Portfolio

Scraper de listados de Zonaprop (alquiler/venta) que exporta a CSV.
Pensado como parte de mi portfolio para freelance de extracción de datos.

## Reglas legales que sigue

- Sin login, sin evadir ningún tipo de bloqueo o CAPTCHA.
- Respeta el límite de páginas del `robots.txt` de Zonaprop (máx. 5 páginas por búsqueda).
- Rate limiting entre requests (3-6 seg aleatorio) para no sobrecargar el servidor.
- User-Agent honesto, identifica un navegador real, no finge ser otro bot.
- Solo extrae para uso propio / portfolio, no para reventa masiva.

## Instalación

**Windows (PowerShell o CMD):**
```powershell
cd zonaprop_scraper
python -m pip install -r requirements.txt
```

**Linux/Mac:**
```bash
cd zonaprop_scraper
pip install -r requirements.txt --break-system-packages
```
(en un entorno virtual, sin el flag `--break-system-packages`)

## Uso

1. Editá `config.py`: elegí zona, tipo de propiedad y operación (alquiler/venta).
2. Ejecuta `scraper.py`
3. El resultado queda en `resultados/zonaprop_listados.csv` (se abre directo con Excel o similares).

## Estado de los selectores

Confirmado: el contenido de Zonaprop viene en HTML estático (no requiere
Playwright). Los selectores en `parsear_listado` ya están validados con
el sitio real (julio 2026), usando atributos `data-qa` en vez de clases CSS
porque son más estables ante rediseños.

**fecha**: no aparece en la página de listado, solo en el detalle de cada aviso.
Por eso no está en la salida, para agregarla hay que hacer el doble de request, seria mas lento.

Si en el futuro Zonaprop cambia su HTML y el scraper deja de encontrar
resultados, usa F12 → click derecho sobre el dato → Inspeccionar y actualizá los selectores en `parsear_listado`.

## Historial acumulado

Cada vez que corra `python scraper.py`, el resultado se suma al CSV
existente (no sobrescribe), con una columna `fecha_scraping` marcando
cuándo se extrajo cada fila, y `aviso_id` (el ID único que Zonaprop asigna
por publicacion) para poder trackear el mismo aviso a través del tiempo 
sin confundirlo con otro. Programando esto con cron para que corra periódicamente
(ej. una vez por día), se arma con el tiempo una serie temporal real de precios
por aviso puede servir como base de un servicio de monitoreo, no solo una extracción
puntual.

la forma de evitar duplicados es por `(aviso_id, fecha_scraping)`: si el mismo aviso
sigue publicado varios días, aparece una fila por día (eso es lo que
querés, para ver su evolución de precio). Si se corre el script dos veces
el mismo día por error, no se duplica esa fila.

## Limitación real: qué "tajada" del mercado ves

El `robots.txt` de Zonaprop permite crawlear resultados hasta la página 5,
y bloquea casi todos los órdenes de clasificación custom, excepto ordenar por precio ascendente. 

Esto es una limitación real del enfoque de scraping público, no un bug.

## Análisis de los datos (analisis.ipynb)

Además del scraper, incluyo un notebook (`analisis.ipynb`) que
toma el CSV y arma un análisis exploratorio: distribución de precios,
precio promedio por m² por barrio, y comparación de precios según
cantidad de ambientes. 

Para abrirlo:
```bash
jupyter notebook analisis.ipynb
```
(en Windows, si no reconoce `jupyter` como comando: `python -m notebook`)

## Próximos pasos ?

- Migrar a Playwright si hace falta (por JS).
- Programar con cron para correr periodicamente y trackear cambios de precio.
- Adaptar `construir_url` para otras zonas/portales.