import requests
from typing import Any

BASE_URL = "https://world.openfoodfacts.org/cgi"

HEADERS = {"User-Agent": "CartWise-DataEngine/1.0 (product-data-integration)"}


def search_products(
    query: str,
    page: int = 1,
    page_size: int = 50,
) -> list[dict[str, Any]]:

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if page < 1 or page_size < 1 or page_size > 100:
        raise ValueError("Invalid pagination parameters")

    response = requests.get(
        f"{BASE_URL}/search.pl",
        params={
            "search_terms": query,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page": page,
            "page_size": page_size,
            "fields": ("code,product_name,brands,categories," "quantity,image_url"),
        },
        headers=HEADERS,
        timeout=20,
    )

    response.raise_for_status()

    data = response.json()

    return [
        normalize_product(product)
        for product in data.get("products", [])
        if product.get("product_name")
    ]


def normalize_product(product: dict[str, Any]) -> dict[str, Any]:

    return {
        "barcode": product.get("code"),
        "product_name": product.get("product_name"),
        "brand": product.get("brands"),
        "category": product.get("categories"),
        "quantity": product.get("quantity"),
        "image_url": product.get("image_url"),
        "source": "open_food_facts",
        "source_product_id": product.get("code"),
    }


def get_product_by_barcode(barcode: str) -> dict[str, Any] | None:
    """Fetch a product from Open Food Facts API v3 using its barcode."""

    if not barcode or not barcode.strip():
        raise ValueError("Barcode cannot be empty")

    response = requests.get(
        f"https://world.openfoodfacts.org/api/v3/product/{barcode.strip()}.json",
        params={
            "product_type": "all",
            "fields": (
                "code,product_name,brands,categories,"
                "quantity,image_url"
            ),
        },
        headers=HEADERS,
        timeout=20,
    )

    if response.status_code == 404:
        return None

    response.raise_for_status()

    data = response.json()

    if data.get("status") != "success":
        return None

    product = data.get("product", {})

    if not product.get("product_name"):
        return None

    return normalize_product(product)
