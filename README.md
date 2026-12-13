# Zonaprop Scraper

A Python scraper that collects rental and sale listings from Zonaprop (an Argentine real estate portal), exports them to CSV and analyzes them in a Jupyter notebook. Built as a portfolio project for freelance data extraction work.

## What you get

A CSV file with one row per listing:

| Column | Meaning |
|---|---|
| `aviso_id` | Listing ID assigned by Zonaprop |
| `fecha_scraping` | Date the row was collected |
| `operacion` | Rent (`alquiler`) or sale (`venta`) |
| `precio`, `moneda` | Price and currency (ARS or USD) |
| `ubicacion` | Neighborhood |
| `m2_totales`, `ambientes`, `dormitorios`, `banos`, `cochera` | Total area (m²), rooms, bedrooms, bathrooms, parking spaces |
| `url_publicacion` | Link to the listing |
| `detalle_original` | Original feature text |

The publication date is not included: it only appears on each listing's detail page, and fetching it would double the number of requests.

## Sample results

Charts from the analysis of Palermo apartment listings collected in July and December 2026.

![Average rent per square meter by area](images/rent-per-m2.png)

![Average sale price per square meter by area](images/sale-per-m2.png)

![Sale price by number of rooms](images/sale-by-rooms.png)

The full analysis is in [analisis.ipynb](analisis.ipynb).

## Responsible scraping

- No login, and no bypassing of blocks or CAPTCHAs.
- Stays within the page limit in Zonaprop's `robots.txt` (5 result pages per search).
- Waits a random 3–6 seconds between requests to avoid overloading the server.
- Sends standard browser headers (`User-Agent` and `Accept-Language`).
- Data is collected for personal and portfolio use, not for bulk resale.

## Installation

```bash
git clone https://github.com/DanVelazco/Scraper-Inmobiliario.git
cd Scraper-Inmobiliario
python -m venv venv
```

Activate the virtual environment (`venv\Scripts\activate` on Windows, `source venv/bin/activate` on Linux/macOS) and install the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

1. Edit `config.py` to choose the property type, operation (rent or sale) and area.
2. Run `python scraper.py`.
3. Find the results in `resultados/zonaprop_listados.csv`, which opens directly in Excel.

## Price history

Each run appends to the existing CSV instead of overwriting it. Rows are deduplicated by `(aviso_id, fecha_scraping)`, so running the script twice on the same day does not duplicate data, while a listing that stays online for several days gets one row per day. Running it on a schedule (for example, a daily cron job) builds a price time series per listing.

## Data analysis

`analisis.ipynb` explores the CSV, with charts you can view directly on GitHub: price distribution, price per m² by neighborhood, and price by number of rooms.

```bash
python -m notebook analisis.ipynb
```

## Limitations

- Zonaprop's `robots.txt` limits crawling to page 5 and blocks most custom sort orders (ascending price is the exception), so each search covers only a slice of the market.
- The selectors rely on `data-qa` attributes, checked against the live site in July 2026. If the site changes its HTML, update `parsear_listado` in `scraper.py`.

## Possible next steps

- Move to Playwright if the site starts requiring JavaScript.
- Schedule periodic runs to track price changes.
- Adapt `construir_url` to other areas or portals.

---

*This README was originally written in Spanish, it was translated using AI.*
