
from app.db.database import get_connection


def get_external_category_mapping(
    source: str,
    external_category: str,
):
    """
    Find an active external category mapping.

    Returns CartWise category and subcategory IDs,
    or None if no mapping exists.
    """

    if not source or not external_category:
        return None

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    m.id,
                    m.category_id,
                    m.subcategory_id,
                    m.confidence,
                    c.name AS category_name,
                    s.name AS subcategory_name
                FROM external_category_mappings m
                JOIN categories c
                    ON c.id = m.category_id
                LEFT JOIN subcategories s
                    ON s.id = m.subcategory_id
                WHERE LOWER(TRIM(m.source)) = LOWER(TRIM(%s))
                  AND LOWER(TRIM(m.external_category)) =
                      LOWER(TRIM(%s))
                  AND m.is_active = TRUE
                  AND c.is_active = TRUE
                  AND (
                      m.subcategory_id IS NULL
                      OR (
                          s.is_active = TRUE
                          AND s.category_id = c.id
                      )
                  )
                LIMIT 1
                """,
                (source, external_category),
            )

            result = cur.fetchone()

    if not result:
        return None

    return {
        "mapping_id": result[0],
        "category_id": result[1],
        "subcategory_id": result[2],
        "confidence": float(result[3]) if result[3] is not None else None,
        "category_name": result[4],
        "subcategory_name": result[5],
    }


def create_external_category_mapping(mapping):
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id, is_active
                FROM categories
                WHERE id = %s
                """,
                (mapping.category_id,),
            )

            category = cur.fetchone()

            if category is None or not category[1]:
                raise ValueError("Category does not exist or is inactive")

            if mapping.subcategory_id is not None:
                cur.execute(
                    """
                    SELECT id
                    FROM subcategories
                    WHERE id = %s
                      AND category_id = %s
                      AND is_active = TRUE
                    """,
                    (
                        mapping.subcategory_id,
                        mapping.category_id,
                    ),
                )

                if cur.fetchone() is None:
                    raise ValueError(
                        "Subcategory does not belong to the selected active category"
                    )

            cur.execute(
                """
                INSERT INTO external_category_mappings (
                    source,
                    external_category,
                    category_id,
                    subcategory_id,
                    confidence
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (source, external_category)
                DO UPDATE SET
                    category_id = EXCLUDED.category_id,
                    subcategory_id = EXCLUDED.subcategory_id,
                    confidence = EXCLUDED.confidence,
                    is_active = TRUE,
                    updated_at = CURRENT_TIMESTAMP
                RETURNING
                    id,
                    source,
                    external_category,
                    category_id,
                    subcategory_id,
                    confidence,
                    is_active
                """,
                (
                    mapping.source.strip().lower(),
                    mapping.external_category.strip(),
                    mapping.category_id,
                    mapping.subcategory_id,
                    mapping.confidence,
                ),
            )

            result = cur.fetchone()

    return {
        "id": result[0],
        "source": result[1],
        "external_category": result[2],
        "category_id": result[3],
        "subcategory_id": result[4],
        "confidence": float(result[5]),
        "is_active": result[6],
    }
