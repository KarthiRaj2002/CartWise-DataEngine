from app.db.database import get_connection
from app.schemas.price_observation import PriceObservationCreate


def create_price_observation(observation: PriceObservationCreate):
    query = """
        INSERT INTO price_observations (
            product_id,
            retailer_id,
            pincode,
            selling_price,
            mrp,
            discount_amount,
            is_available,
            source,
            source_reference,
            observed_at,
            idempotency_key
        )
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s,
            COALESCE(%s, CURRENT_TIMESTAMP),
            %s
        )
        ON CONFLICT (idempotency_key)
        WHERE idempotency_key IS NOT NULL
        DO NOTHING
        RETURNING *
    """

    values = (
        observation.product_id,
        observation.retailer_id,
        observation.pincode,
        observation.selling_price,
        observation.mrp,
        observation.discount_amount,
        observation.is_available,
        observation.source,
        observation.source_reference,
        observation.observed_at,
        observation.idempotency_key,
    )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)

            row = cur.fetchone()

            if row:
                columns = [column.name for column in cur.description]
                return dict(zip(columns, row))

            cur.execute(
                """
                SELECT *
                FROM price_observations
                WHERE idempotency_key = %s
                """,
                (observation.idempotency_key,),
            )

            existing_row = cur.fetchone()

            if existing_row is None:
                raise RuntimeError("Could not retrieve the existing price observation")

            columns = [column.name for column in cur.description]
            existing = dict(zip(columns, existing_row))

            fields_to_compare = (
                "product_id",
                "retailer_id",
                "pincode",
                "selling_price",
                "mrp",
                "discount_amount",
                "is_available",
                "source",
                "source_reference",
            )

            for field in fields_to_compare:
                if existing[field] != getattr(observation, field):
                    raise ValueError(
                        "Idempotency key already exists with different data"
                    )

            if (
                observation.observed_at is not None
                and existing["observed_at"] != observation.observed_at
            ):
                raise ValueError("Idempotency key already exists with different data")

            return existing


def get_price_observations(product_id: int, pincode: str = None):
    query = """
        SELECT
            po.*,
            p.product_name,
            p.brand,
            r.retailer_name,
            CASE
                WHEN po.source = 'manual_test' THEN TRUE
                ELSE FALSE
            END AS is_test_data
        FROM price_observations po
        JOIN products p ON po.product_id = p.id
        JOIN retailers r ON po.retailer_id = r.id
        WHERE po.product_id = %s
    """

    values = [product_id]

    if pincode:
        query += " AND po.pincode = %s"
        values.append(pincode)

    query += " ORDER BY po.observed_at DESC"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, tuple(values))

            columns = [column.name for column in cur.description]

            return [dict(zip(columns, row)) for row in cur.fetchall()]
