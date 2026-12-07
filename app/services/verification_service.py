from app.db.database import get_connection


def review_price_observation(
    observation_id: int,
    status: str,
    verification_note: str = None,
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

            return dict(zip(columns, row))