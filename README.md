# SCT_SD_4 — Product Data Scraper

This is a beginner-friendly Python scraper that fetches a webpage, extracts product details, displays them in the terminal, and saves them to `products.csv`.

Project structure

product-scraper/

- `scraper.py` — main scraper script
- `products.csv` — sample output file
- `requirements.txt` — Python dependencies
- `README.md` — this file

Quick start

1. Create and activate a Python environment (recommended):

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the scraper:

```bash
python scraper.py https://example.com/products
```

Notes

- The scraper uses simple heuristics to find product entries (class or id containing "product", "item", or "card"). It works for many basic pages but may need adjustments for complex sites.
- Handle missing values gracefully: fields not found are written as `N/A`.
- `products.csv` is overwritten each run.

If you want, I can add a small demo HTML file to test locally or adapt the scraper for a specific website.
