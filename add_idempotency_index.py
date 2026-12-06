from app.db.database import get_connection

conn = get_connection()

try:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_price_observations_idempotency_key
            ON price_observations (idempotency_key)
            WHERE idempotency_key IS NOT NULL;
        """)

    conn.commit()
    print("Unique idempotency index created successfully")

finally:
    conn.close()