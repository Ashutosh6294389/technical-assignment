#!/usr/bin/env python3
"""
scraper.py — Product Information Extraction from MDComputers.in

Given a search term, this program:
  1. Builds the corresponding MDComputers search-results URL.
  2. Retrieves the search-results page.
  3. Parses the HTML.
  4. Extracts each product's name and selling price.
  5. Displays the results in a clear, readable table.

Usage:
    python scraper.py                      # prompts for a search term
    python scraper.py "external hard drive"  # search term as an argument

Dependencies:
    pip install requests beautifulsoup4
"""

import re
import sys
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup

SEARCH_ENDPOINT = "https://mdcomputers.in/index.php"
REQUEST_HEADERS = {
    # A realistic User-Agent avoids being blocked by basic bot filters.
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
REQUEST_TIMEOUT_SECONDS = 15


def build_search_url(search_term: str) -> str:
    """Build the MDComputers OpenCart search-results URL for a term."""
    query_params = {"route": "product/search", "search": search_term}
    return f"{SEARCH_ENDPOINT}?{urlencode(query_params)}"


def fetch_search_page(url: str) -> str:
    """
    Retrieve the HTML for the given URL.

    Raises requests.exceptions.RequestException on any network or
    HTTP-level failure so the caller can report it cleanly.
    """
    response = requests.get(url, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.text


def _clean_text(text: str) -> str:
    """Collapse repeated whitespace and strip the result."""
    return re.sub(r"\s+", " ", text).strip()


def _looks_like_name(text: str) -> bool:
    """
    Reject text that clearly isn't a product name — most importantly the
    discount-badge label (e.g. "-34%") that MDComputers renders inside
    the same image link as the product thumbnail. A real product name is
    never just a bare percentage.
    """
    text = text.strip()
    if not text:
        return False
    if re.fullmatch(r"-?\d+%", text):
        return False
    return True


def extract_products(html: str) -> list[dict]:
    """
    Parse a MDComputers search-results page and return a list of
    {"name": <product name>, "price": <selling price>} dictionaries.

    MDComputers runs on the OpenCart platform. OpenCart themes vary in
    the exact CSS class names they use for a product card (e.g.
    'product-thumb', 'product-layout', 'product-item'), and that class
    can change whenever the site's theme is updated. To stay resilient
    to that, we don't hard-code a single class name. Instead, we look
    for any container whose class name contains the word "product".

    Each card typically contains two links to the same product page: one
    wrapping the thumbnail image (which, on this site, also wraps a
    discount-percentage badge like "-34%"), and one wrapping the actual
    title text, usually inside a heading tag (h2-h5). Naively taking
    "the first link in the card" can grab the image/badge link and
    mistake its badge text for the product name, so we deliberately:
      1. look inside a heading tag first, since that's where the real
         title link lives, and
      2. if that fails, fall back to scanning every product link in the
         card and skipping any whose text is just a discount badge.
    """
    soup = BeautifulSoup(html, "html.parser")
    products = []
    seen_product_links = set()

    product_containers = soup.find_all(["div", "li"], class_=re.compile(r"product", re.I))

    for container in product_containers:
        name = None
        link_href = None

        heading = container.find(["h1", "h2", "h3", "h4", "h5"])
        if heading:
            heading_link = heading.find("a", href=re.compile(r"/product/"))
            if heading_link:
                candidate = _clean_text(heading_link.get_text())
                if _looks_like_name(candidate):
                    name = candidate
                    link_href = heading_link.get("href", "")

        if name is None:
            for candidate_link in container.find_all("a", href=re.compile(r"/product/")):
                candidate = _clean_text(candidate_link.get_text())
                if _looks_like_name(candidate):
                    name = candidate
                    link_href = candidate_link.get("href", "")
                    break

        # The same product often appears twice in a card (image link +
        # title link); only record it once.
        if name is None or link_href in seen_product_links:
            continue

        # Prefer the theme's dedicated price element; fall back to a
        # currency-pattern search over the card's text if that isn't
        # found (e.g. a differently named price wrapper). Sites often
        # show a struck-through original price alongside the selling
        # price (e.g. "₹14,000 ₹9,290") — the selling price is the
        # final (discounted) figure, so the last match is used.
        price_element = container.find(class_=re.compile(r"price", re.I))
        price_source_text = (
            price_element.get_text(" ") if price_element else container.get_text(" ")
        )
        price_matches = re.findall(r"₹\s?[\d,]+(?:\.\d+)?", price_source_text)
        price_text = _clean_text(price_matches[-1]) if price_matches else "N/A"

        products.append({"name": name, "price": price_text})
        seen_product_links.add(link_href)

    return products


def display_products(products: list[dict], search_term: str) -> None:
    """Print the extracted products in a clear, readable table."""
    if not products:
        print(f'No products were found for "{search_term}".')
        return

    print(f'\nProducts found for "{search_term}":\n')
    header = f"{'#':<4}{'Product Name':<70}{'Selling Price'}"
    print(header)
    print("-" * len(header) + "-" * 20)

    for index, product in enumerate(products, start=1):
        name = product["name"]
        if len(name) > 66:
            name = name[:63] + "..."
        print(f"{index:<4}{name:<70}{product['price']}")
    print()


def main() -> None:
    # Accept the search term either as a command-line argument or,
    # if none was given, prompt for it interactively. Either way the
    # term is never hard-coded.
    if len(sys.argv) > 1:
        search_term = " ".join(sys.argv[1:]).strip()
    else:
        search_term = input("Enter search term: ").strip()

    if not search_term:
        print("Error: search term cannot be empty.", file=sys.stderr)
        sys.exit(1)

    url = build_search_url(search_term)

    try:
        html = fetch_search_page(url)
    except requests.exceptions.RequestException as error:
        print(f"Error: could not retrieve search results ({error}).", file=sys.stderr)
        sys.exit(1)

    products = extract_products(html)
    display_products(products, search_term)


if __name__ == "__main__":
    main()