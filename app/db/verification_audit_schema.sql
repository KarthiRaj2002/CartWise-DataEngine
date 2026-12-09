CREATE TABLE IF NOT EXISTS price_observation_reviews (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    observation_id BIGINT NOT NULL
        REFERENCES price_observations(id) ON DELETE CASCADE,

    previous_status VARCHAR(20) NOT NULL,
    new_status VARCHAR(20) NOT NULL,

    reviewer_identity VARCHAR(150) NOT NULL,
    review_note TEXT,

    reviewed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_review_previous_status
        CHECK (previous_status IN ('pending', 'verified', 'rejected')),

    CONSTRAINT chk_review_new_status
        CHECK (new_status IN ('verified', 'rejected'))
);

CREATE INDEX IF NOT EXISTS idx_observation_reviews_observation
ON price_observation_reviews (observation_id);

CREATE INDEX IF NOT EXISTS idx_observation_reviews_reviewed_at
ON price_observation_reviews (reviewed_at DESC);