
import re

from app.db.database import get_connection
from app.collectors.open_food_facts import (
    search_products,
    get_product_by_barcode,
)


def parse_product_quantity(quantity: str | None):
    """Convert quantities such as '400.0 g' into value and unit."""

    if not quantity:
        return None, None

    match = re.fullmatch(
        r"\s*(\d+(?:[.,]\d+)?)\s*([a-zA-Zµμ]+)?\s*",
        quantity,
    )

    if not match:
        return None, None

    value = float(match.group(1).replace(",", "."))
    unit = match.group(2).lower() if match.group(2) else None

    return value, unit


def import_open_food_facts_products(
    query: str,
    page: int = 1,
    page_size: int = 50,
):
    external_products = search_products(
        query=query,
        page=page,
        page_size=page_size,
    )

    imported = 0
    skipped = 0
    errors = []

    with get_connection() as conn:
        with conn.cursor() as cur:

            for product in external_products:
                barcode = product.get("barcode")
                product_name = product.get("product_name")

                if not barcode or not product_name:
                    skipped += 1
                    continue

                quantity_value, quantity_unit = parse_product_quantity(
                    product.get("quantity")
                )

                try:
                    cur.execute("SAVEPOINT product_import")

                    cur.execute(
                        """
                        INSERT INTO products (
                            barcode,
                            product_name,
                            brand,
                            category,
                            subcategory,
                            quantity_value,
                            quantity_unit,
                            image_url,
                            source,
                            source_product_id
                        )
                        VALUES (
                            %s, %s, %s, %s, NULL,
                            %s, %s, %s, %s, %s
                        )
                        ON CONFLICT (barcode)
                        WHERE barcode IS NOT NULL
                          AND TRIM(barcode) <> ''
                        DO UPDATE SET
                            product_name = EXCLUDED.product_name,
                            brand = COALESCE(
                                EXCLUDED.brand, products.brand
                            ),
                            category = COALESCE(
                                EXCLUDED.category, products.category
                            ),
                            quantity_value = COALESCE(
                                EXCLUDED.quantity_value,
                                products.quantity_value
                            ),
                            quantity_unit = COALESCE(
                                EXCLUDED.quantity_unit,
                                products.quantity_unit
                            ),
                            image_url = COALESCE(
                                EXCLUDED.image_url, products.image_url
                            ),
                            source = EXCLUDED.source,
                            source_product_id = EXCLUDED.source_product_id,
                            updated_at = CURRENT_TIMESTAMP
                        RETURNING id
                        """,
                        (
                            barcode,
                            product_name,
                            product.get("brand"),
                            product.get("category"),
                            quantity_value,
                            quantity_unit,
                            product.get("image_url"),
                            "open_food_facts",
                            product.get("source_product_id"),
                        ),
                    )

                    cur.fetchone()
                    imported += 1

                    cur.execute("RELEASE SAVEPOINT product_import")

                except Exception as error:
                    cur.execute("ROLLBACK TO SAVEPOINT product_import")
                    cur.execute("RELEASE SAVEPOINT product_import")

                    errors.append({
                        "barcode": barcode,
                        "error": str(error),
                    })

    return {
        "success": True,
        "source": "open_food_facts",
        "fetched": len(external_products),
        "imported": imported,
        "skipped": skipped,
        "errors": errors,
    }


def import_open_food_facts_by_barcode(barcode: str):
    product = get_product_by_barcode(barcode)

    if product is None:
        return {
            "success": False,
            "message": "Product not found in Open Food Facts",
            "barcode": barcode,
        }

    quantity_value, quantity_unit = parse_product_quantity(
        product.get("quantity")
    )

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO products (
                        barcode,
                        product_name,
                        brand,
                        category,
                        subcategory,
                        quantity_value,
                        quantity_unit,
                        image_url,
                        source,
                        source_product_id
                    )
                    VALUES (
                        %s, %s, %s, %s, NULL,
                        %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (barcode)
                    WHERE barcode IS NOT NULL
                      AND TRIM(barcode) <> ''
                    DO UPDATE SET
                        product_name = EXCLUDED.product_name,
                        brand = COALESCE(
                            EXCLUDED.brand, products.brand
                        ),
                        category = COALESCE(
                            EXCLUDED.category, products.category
                        ),
                        quantity_value = COALESCE(
                            EXCLUDED.quantity_value,
                            products.quantity_value
                        ),
                        quantity_unit = COALESCE(
                            EXCLUDED.quantity_unit,
                            products.quantity_unit
                        ),
                        image_url = COALESCE(
                            EXCLUDED.image_url, products.image_url
                        ),
                        source = EXCLUDED.source,
                        source_product_id = EXCLUDED.source_product_id,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING id, quantity_value, quantity_unit
                    """,
                    (
                        product["barcode"],
                        product["product_name"],
                        product.get("brand"),
                        product.get("category"),
                        quantity_value,
                        quantity_unit,
                        product.get("image_url"),
                        "open_food_facts",
                        product.get("source_product_id"),
                    ),
                )

                result = cur.fetchone()

                if result is None:
                    raise RuntimeError(
                        "Product insert/update did not return an ID"
                    )

    except Exception as error:
        print("BARCODE INGESTION ERROR:", repr(error))
        raise

    return {
        "success": True,
        "message": "Product imported or updated successfully",
        "product_id": result[0],
        "product": product,
    }
