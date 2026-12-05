from app.db.database import get_connection
from app.schemas.product import ProductCreate


def create_product(product: ProductCreate):
    query = """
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
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s
        )
        RETURNING *
    """

    values = (
        product.barcode,
        product.product_name,
        product.brand,
        product.category,
        product.subcategory,
        product.quantity_value,
        product.quantity_unit,
        product.image_url,
        product.source,
        product.source_product_id,
    )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)
            row = cur.fetchone()

            columns = [column.name for column in cur.description]

            return dict(zip(columns, row))


def get_all_products():
    query = """
        SELECT *
        FROM products
        ORDER BY id DESC
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)

            columns = [column.name for column in cur.description]

            return [dict(zip(columns, row)) for row in cur.fetchall()]


def search_products(search: str):
    query = """
        SELECT *
        FROM products
        WHERE
            product_name ILIKE %s
            OR brand ILIKE %s
            OR barcode = %s
            OR category ILIKE %s
        ORDER BY product_name ASC
        LIMIT 50
    """

    search_term = f"%{search}%"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    search_term,
                    search_term,
                    search,
                    search_term,
                ),
            )

            columns = [column.name for column in cur.description]

            return [dict(zip(columns, row)) for row in cur.fetchall()]
