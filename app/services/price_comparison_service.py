from app.db.database import get_connection
from app.services.retailer_service import is_retailer_serviceable


def calculate_price_summary(prices: list[float]):
    if not prices:
        return {
            "lowest_price": None,
            "highest_price": None,
            "average_price": None,
            "potential_savings": None,
        }

    lowest_price = min(prices)
    highest_price = max(prices)

    average_price = round(sum(prices) / len(prices), 2)

    potential_savings = (
        round(highest_price - lowest_price, 2) if len(prices) >= 2 else None
    )

    return {
        "lowest_price": lowest_price,
        "highest_price": highest_price,
        "average_price": average_price,
        "potential_savings": potential_savings,
    }


def compare_product_prices(product_id: int, pincode: str):
    query = """
        SELECT DISTINCT ON (po.retailer_id)
            po.product_id,
            p.product_name,
            p.brand,
            po.retailer_id,
            r.retailer_name,
            po.pincode,
            po.selling_price,
            po.mrp,
            po.discount_amount,
            po.is_available,
            po.source,
            po.verification_status,
            po.reviewed_at,
            po.verification_note,
            po.observed_at,

            CASE
                WHEN po.observed_at >= CURRENT_TIMESTAMP - INTERVAL '24 hours'
                THEN 'fresh'
                ELSE 'stale'
            END AS freshness_status,

            CASE
                WHEN po.source = 'manual_test'
                THEN TRUE
                ELSE FALSE
            END AS is_test_data

        FROM price_observations po

        JOIN products p
            ON po.product_id = p.id

        JOIN retailers r
            ON po.retailer_id = r.id

        WHERE
            po.product_id = %s
            AND po.pincode = %s

        ORDER BY
            po.retailer_id,
            po.observed_at DESC,
            po.id DESC
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (product_id, pincode))
            columns = [column.name for column in cur.description]

            observations = [dict(zip(columns, row)) for row in cur.fetchall()]

    # Keep only retailers that serve the requested PIN code.
    observations = [
        item
        for item in observations
        if is_retailer_serviceable(item["retailer_id"], pincode)
    ]

    # Only fresh, available, genuine observations qualify.
    available_prices = [
        item
        for item in observations
        if item["is_available"]
        and item["freshness_status"] == "fresh"
        and not item["is_test_data"]
        and item["verification_status"] == "verified"
    ]

    available_prices.sort(key=lambda item: item["selling_price"])

    stale_prices = [
        item
        for item in observations
        if item["is_available"]
        and item["freshness_status"] == "stale"
        and not item["is_test_data"]
        and item["verification_status"] == "verified"
    ]

    test_data = [item for item in observations if item["is_test_data"]]
    pending_observations = [
        item
        for item in observations
        if item["verification_status"] == "pending" and not item["is_test_data"]
    ]

    rejected_observations = [
        item
        for item in observations
        if item["verification_status"] == "rejected" and not item["is_test_data"]
    ]
    unavailable_retailers = [
        item for item in observations
        if not item["is_available"]
        and not item["is_test_data"]
        and item["verification_status"] == "verified"
]

    cheapest = available_prices[0] if available_prices else None

    prices_only = [float(item["selling_price"]) for item in available_prices]

    summary = calculate_price_summary(prices_only)

    return {
        "product_id": product_id,
        "pincode": pincode,
        "summary": summary,
        "retailer_count": len(observations),
        "available_retailer_count": len(available_prices),
        "cheapest_price": cheapest,
        "prices": available_prices,
        "stale_prices": stale_prices,
        "test_data_observations": test_data,
        "pending_observations": pending_observations,
        "rejected_observations": rejected_observations,
        "unavailable_retailers": unavailable_retailers,
    }

