
from app.db.database import get_connection
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    SubcategoryCreate,
    SubcategoryUpdate,
)


def _row_to_dict(cursor, row):
    columns = [column.name for column in cursor.description]
    return dict(zip(columns, row))


def create_category(category: CategoryCreate):
    query = """
        INSERT INTO categories (name, slug, description)
        VALUES (%s, %s, %s)
        RETURNING *
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (category.name.strip(), category.slug.strip(), category.description),
            )
            return _row_to_dict(cur, cur.fetchone())


def get_categories(include_inactive: bool = False):
    query = """
        SELECT id, name, slug, description, is_active
        FROM categories
    """

    if not include_inactive:
        query += " WHERE is_active = TRUE"

    query += " ORDER BY name ASC"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return [_row_to_dict(cur, row) for row in cur.fetchall()]


def update_category(category_id: int, category: CategoryUpdate):
    updates = category.model_dump(exclude_unset=True)

    if not updates:
        return get_category_by_id(category_id)

    allowed_fields = {"name", "slug", "description", "is_active"}
    updates = {
        key: value.strip() if isinstance(value, str) and key in {"name", "slug"} else value
        for key, value in updates.items()
        if key in allowed_fields
    }

    set_clause = ", ".join(f"{key} = %s" for key in updates)
    values = list(updates.values()) + [category_id]

    query = f"""
        UPDATE categories
        SET {set_clause}, updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        RETURNING *
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)
            row = cur.fetchone()
            return _row_to_dict(cur, row) if row else None


def get_category_by_id(category_id: int):
    query = """
        SELECT id, name, slug, description, is_active
        FROM categories
        WHERE id = %s
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (category_id,))
            row = cur.fetchone()
            return _row_to_dict(cur, row) if row else None


def create_subcategory(subcategory: SubcategoryCreate):
    query = """
        INSERT INTO subcategories (category_id, name, slug)
        VALUES (%s, %s, %s)
        RETURNING *
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    subcategory.category_id,
                    subcategory.name.strip(),
                    subcategory.slug.strip(),
                ),
            )
            return _row_to_dict(cur, cur.fetchone())


def get_subcategories(
    category_id: int | None = None,
    include_inactive: bool = False,
):
    conditions = []
    values = []

    if category_id is not None:
        conditions.append("category_id = %s")
        values.append(category_id)

    if not include_inactive:
        conditions.append("is_active = TRUE")

    query = """
        SELECT id, category_id, name, slug, is_active
        FROM subcategories
    """

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY name ASC"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)
            return [_row_to_dict(cur, row) for row in cur.fetchall()]


def update_subcategory(
    subcategory_id: int,
    subcategory: SubcategoryUpdate,
):
    updates = subcategory.model_dump(exclude_unset=True)

    if not updates:
        return get_subcategory_by_id(subcategory_id)

    allowed_fields = {"name", "slug", "is_active"}
    updates = {
        key: value.strip() if isinstance(value, str) and key in {"name", "slug"} else value
        for key, value in updates.items()
        if key in allowed_fields
    }

    set_clause = ", ".join(f"{key} = %s" for key in updates)
    values = list(updates.values()) + [subcategory_id]

    query = f"""
        UPDATE subcategories
        SET {set_clause}, updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        RETURNING *
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)
            row = cur.fetchone()
            return _row_to_dict(cur, row) if row else None


def get_subcategory_by_id(subcategory_id: int):
    query = """
        SELECT id, category_id, name, slug, is_active
        FROM subcategories
        WHERE id = %s
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (subcategory_id,))
            row = cur.fetchone()
            return _row_to_dict(cur, row) if row else None


def get_category_tree():
    query = """
        SELECT
            c.id AS category_id,
            c.name AS category_name,
            c.slug AS category_slug,
            c.description,
            c.is_active AS category_is_active,
            s.id AS subcategory_id,
            s.name AS subcategory_name,
            s.slug AS subcategory_slug,
            s.is_active AS subcategory_is_active
        FROM categories c
        LEFT JOIN subcategories s
            ON s.category_id = c.id
            AND s.is_active = TRUE
        WHERE c.is_active = TRUE
        ORDER BY c.name, s.name
    """

    categories = {}

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)

            for row in cur.fetchall():
                (
                    category_id,
                    category_name,
                    category_slug,
                    description,
                    category_is_active,
                    subcategory_id,
                    subcategory_name,
                    subcategory_slug,
                    subcategory_is_active,
                ) = row

                if category_id not in categories:
                    categories[category_id] = {
                        "id": category_id,
                        "name": category_name,
                        "slug": category_slug,
                        "description": description,
                        "is_active": category_is_active,
                        "subcategories": [],
                    }

                if subcategory_id is not None:
                    categories[category_id]["subcategories"].append({
                        "id": subcategory_id,
                        "name": subcategory_name,
                        "slug": subcategory_slug,
                        "is_active": subcategory_is_active,
                    })

    return list(categories.values())
