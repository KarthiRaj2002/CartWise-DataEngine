from app.db.database import get_connection
from app.schemas.retailer import RetailerCreate, RetailerPincodeCreate


def create_retailer(retailer: RetailerCreate):
    query = """
        INSERT INTO retailers (
            retailer_name,
            retailer_code,
            website_url,
            description
        )
        VALUES (%s, %s, %s, %s)
        RETURNING *
    """

    values = (
        retailer.retailer_name,
        retailer.retailer_code,
        str(retailer.website_url) if retailer.website_url else None,
        retailer.description,
    )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)
            row = cur.fetchone()
            columns = [column.name for column in cur.description]

            return dict(zip(columns, row))


def get_all_retailers():
    query = """
        SELECT *
        FROM retailers
        ORDER BY retailer_name ASC
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            columns = [column.name for column in cur.description]

            return [
                dict(zip(columns, row))
                for row in cur.fetchall()
            ]


def add_retailer_pincode(retailer_id: int, pincode: RetailerPincodeCreate):
    query = """
        INSERT INTO retailer_serviceable_pincodes (
            retailer_id,
            pincode,
            is_serviceable
        )
        VALUES (%s, %s, %s)
        ON CONFLICT (retailer_id, pincode)
        DO UPDATE SET
            is_serviceable = EXCLUDED.is_serviceable
        RETURNING *
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    retailer_id,
                    pincode.pincode,
                    pincode.is_serviceable,
                ),
            )

            row = cur.fetchone()
            columns = [column.name for column in cur.description]

            return dict(zip(columns, row))
        
def is_retailer_serviceable(retailer_id: int, pincode: str):
    query = """
        SELECT is_serviceable
        FROM retailer_serviceable_pincodes
        WHERE retailer_id = %s
          AND pincode = %s
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (retailer_id, pincode))
            row = cur.fetchone()

            return row[0] if row else False
        

def is_retailer_active(retailer_id: int):
    query = """
        SELECT is_active
        FROM retailers
        WHERE id = %s
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (retailer_id,))
            row = cur.fetchone()

            return row[0] if row else False
