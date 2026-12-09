from app.db.database import get_connection


def review_price_observation(
    observation_id: int,
    status: str,
    verification_note: str = None,
    reviewer_identity: str = "admin_api_key",
):
    if status not in ("verified", "rejected"):
        raise ValueError("Status must be verified or rejected")

    query = """
        UPDATE price_observations
        SET
            verification_status = %s,
            reviewed_at = CURRENT_TIMESTAMP,
            verification_note = %s
        WHERE id = %s
          AND verification_status = 'pending'
          AND source = 'community_report'
        RETURNING *
    """

    audit_query = """
        INSERT INTO price_observation_reviews (
            observation_id,
            previous_status,
            new_status,
            reviewer_identity,
            review_note
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (status, verification_note, observation_id),
            )

            row = cur.fetchone()

            if row is None:
                return None

            columns = [column.name for column in cur.description]
            reviewed_observation = dict(zip(columns, row))

            cur.execute(
                audit_query,
                (
                    observation_id,
                    "pending",
                    status,
                    reviewer_identity,
                    verification_note,
                ),
            )

            return reviewed_observation