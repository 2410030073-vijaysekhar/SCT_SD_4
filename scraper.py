#!/usr/bin/env python3
"""
Simple Product Data Scraper
- Uses `requests` to fetch a webpage
- Uses `BeautifulSoup` to parse HTML and extract product info
- Writes results to `products.csv`

Usage:
    python scraper.py https://example.com/products

Keep this script beginner-friendly and well-commented.
"""

import sys
import re
import csv
import requests
from bs4 import BeautifulSoup


def fetch_html(url, timeout=10):
    """Fetch page HTML using requests and handle network errors."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; product-scraper/1.0)"}
        resp = requests.get(url, timeout=timeout, headers=headers)
        resp.raise_for_status()
        return resp.text
    except requests.exceptions.RequestException as e:
        # Print a friendly message and exit for network/URL errors.
        print(f"Network error or invalid URL: {e}")
        sys.exit(1)


def find_product_containers(soup):
    """
    Heuristic: return elements that likely represent products.
    We look for tags whose class or id contains common words like "product", "item", or "card".
    This keeps the scraper generic so it can work with many simple e-commerce pages.
    """
    candidates = []
    for tag in soup.find_all(True):
        cls = " ".join(tag.get("class") or [])
        idv = tag.get("id") or ""
        # If the tag name, class, or id contains hints that it's a product container, keep it.
        if re.search(r"product|item|card", f"{cls} {idv} {tag.name}", re.I):
            candidates.append(tag)

    # Filter out very small/irrelevant tags by requiring some text length or child elements.
    filtered = [c for c in candidates if len(c.get_text(strip=True)) > 10 or c.find(["h1","h2","h3","a","img","span"]) ]
    return filtered


def extract_name(container):
    """Try common patterns to extract a product name."""
    # Common selectors to try first
    selectors = [".product-name", ".name", ".title", "h2", "h3", "h4", "a"]
    for sel in selectors:
        el = container.select_one(sel)
        if el and el.get_text(strip=True):
            return el.get_text(strip=True)

    # Fallback: use image alt text if available
    img = container.find("img")
    if img and img.get("alt"):
        return img.get("alt").strip()

    # Final fallback: first 100 chars of container text
    text = container.get_text(separator=" ", strip=True)
    return text[:100] if text else "N/A"


def extract_price(container):
    """Try to find a price using class hints or currency regex in text."""
    # Try price-specific classes first
    price_el = container.select_one('.price, .product-price, .cost, .amount')
    if price_el and price_el.get_text(strip=True):
        return price_el.get_text(strip=True)

    # Search the container text for currency patterns like $12.99, €9, or 10 USD
    text = container.get_text(separator=" ", strip=True)
    m = re.search(r'([$€£]\s?[0-9]+(?:[.,][0-9]{2})?)', text)
    if m:
        return m.group(1)

    m2 = re.search(r'([0-9]+(?:[.,][0-9]{2})?)\s?(USD|EUR|GBP)', text, re.I)
    if m2:
        return f"{m2.group(1)} {m2.group(2).upper()}"

    return "N/A"


def extract_rating(container):
    """Try to extract a product rating. Return 'N/A' if not found."""
    rating_el = container.select_one('.rating, .stars, .product-rating')
    if rating_el and rating_el.get_text(strip=True):
        m = re.search(r'([0-9]+(?:[.,][0-9])?)', rating_el.get_text())
        if m:
            return m.group(1).replace(',', '.')

    # Some sites put rating in attributes
    for attr in ("aria-label", "title", "data-rating"):
        val = container.get(attr)
        if val:
            m = re.search(r'([0-9]+(?:[.,][0-9])?)', val)
            if m:
                return m.group(1).replace(',', '.')

    # Look for patterns like "4.5 out of 5" in the text
    text = container.get_text(separator=" ", strip=True)
    m = re.search(r'([0-9]+(?:[.,][0-9])?)\s*(?:out of)?\s*5', text)
    if m:
        return m.group(1).replace(',', '.')

    return "N/A"


def scrape(url):
    """Main scraping logic: fetch page, find containers, extract fields."""
    html = fetch_html(url)
    soup = BeautifulSoup(html, 'html.parser')

    containers = find_product_containers(soup)

    # If we couldn't detect containers, treat the whole page as one product candidate
    if not containers:
        containers = [soup]

    products = []
    # Limit how many containers we process to avoid huge pages
    for c in containers[:50]:
        name = extract_name(c)
        price = extract_price(c)
        rating = extract_rating(c)

        # Skip empty results
        if name == 'N/A' and price == 'N/A' and rating == 'N/A':
            continue

        products.append({
            'name': name,
            'price': price,
            'rating': rating
        })

    return products


def save_to_csv(products, filename='products.csv'):
    """Write the list of product dicts to a CSV file with headers."""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['Product Name', 'Product Price', 'Product Rating'])
        writer.writeheader()
        for p in products:
            writer.writerow({'Product Name': p['name'], 'Product Price': p['price'], 'Product Rating': p['rating']})


def main():
    # Basic argument handling: expect the target URL as the first argument.
    if len(sys.argv) < 2:
        print('Usage: python scraper.py <URL>')
        sys.exit(1)

    url = sys.argv[1]

    products = scrape(url)

    if not products:
        print('No products found or page structure is not recognized.')
        sys.exit(0)

    # Display results in terminal
    for i, p in enumerate(products, start=1):
        print(f"{i}. {p['name']}\n   Price: {p['price']}\n   Rating: {p['rating']}\n")

    # Save to CSV (gracefully overwrite existing file)
    save_to_csv(products)
    print(f"Saved {len(products)} products to products.csv")


if __name__ == '__main__':
    main()
