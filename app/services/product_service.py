
from app.db.database import get_connection
from app.schemas.product import ProductCreate


def create_product(product: ProductCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:

            category_name = product.category
            subcategory_name = product.subcategory

            # Validate and retrieve the selected category.
            if product.category_id is not None:
                cur.execute(
                    """
                    SELECT name
                    FROM categories
                    WHERE id = %s AND is_active = TRUE
                    """,
                    (product.category_id,),
                )
                category_row = cur.fetchone()

                if not category_row:
                    raise ValueError("Category not found or inactive")

                category_name = category_row[0]

            # A subcategory must belong to the selected category.
            if product.subcategory_id is not None:
                if product.category_id is None:
                    raise ValueError(
                        "category_id is required when subcategory_id is provided"
                    )

                cur.execute(
                    """
                    SELECT name
                    FROM subcategories
                    WHERE id = %s
                      AND category_id = %s
                      AND is_active = TRUE
                    """,
                    (product.subcategory_id, product.category_id),
                )
                subcategory_row = cur.fetchone()

                if not subcategory_row:
                    raise ValueError(
                        "Subcategory does not belong to the selected category "
                        "or is inactive"
                    )

                subcategory_name = subcategory_row[0]

            query = """
                INSERT INTO products (
                    barcode,
                    product_name,
                    brand,
                    category,
                    subcategory,
                    category_id,
                    subcategory_id,
                    quantity_value,
                    quantity_unit,
                    image_url,
                    source,
                    source_product_id
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
                RETURNING *
            """

            values = (
                product.barcode,
                product.product_name,
                product.brand,
                category_name,
                subcategory_name,
                product.category_id,
                product.subcategory_id,
                product.quantity_value,
                product.quantity_unit,
                product.image_url,
                product.source,
                product.source_product_id,
            )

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

            return [
                dict(zip(columns, row))
                for row in cur.fetchall()
            ]


def search_products(
    search: str | None = None,
    category_id: int | None = None,
    subcategory_id: int | None = None,
    limit: int = 50,
    offset: int = 0,
    sort_by: str = "name_asc",
):
    conditions = []
    values = []

    if search:
        search_term = f"%{search}%"

        conditions.append("""
            (
                product_name ILIKE %s
                OR brand ILIKE %s
                OR barcode = %s
                OR category ILIKE %s
                OR subcategory ILIKE %s
            )
        """)

        values.extend([
            search_term,
            search_term,
            search,
            search_term,
            search_term,
        ])

    if category_id is not None:
        conditions.append("category_id = %s")
        values.append(category_id)

    if subcategory_id is not None:
        conditions.append("subcategory_id = %s")
        values.append(subcategory_id)

    query = """
        SELECT *
        FROM products
    """

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    # Whitelisted sorting prevents SQL injection.
    sort_options = {
        "name_asc": "product_name ASC",
        "name_desc": "product_name DESC",
        "newest": "created_at DESC",
        "oldest": "created_at ASC",
    }

    order_clause = sort_options.get(sort_by)

    if order_clause is None:
        raise ValueError("Invalid sort option")

    query += f" ORDER BY {order_clause}, id DESC"
    query += " LIMIT %s OFFSET %s"

    values.extend([limit, offset])

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)

            columns = [column.name for column in cur.description]

            return [
                dict(zip(columns, row))
                for row in cur.fetchall()
            ]


def count_products(
    search: str | None = None,
    category_id: int | None = None,
    subcategory_id: int | None = None,
):
    conditions = []
    values = []

    if search:
        search_term = f"%{search}%"

        conditions.append("""
            (
                product_name ILIKE %s
                OR brand ILIKE %s
                OR barcode = %s
                OR category ILIKE %s
                OR subcategory ILIKE %s
            )
        """)

        values.extend([
            search_term,
            search_term,
            search,
            search_term,
            search_term,
        ])

    if category_id is not None:
        conditions.append("category_id = %s")
        values.append(category_id)

    if subcategory_id is not None:
        conditions.append("subcategory_id = %s")
        values.append(subcategory_id)

    query = "SELECT COUNT(*) FROM products"

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)
            return cur.fetchone()[0]
