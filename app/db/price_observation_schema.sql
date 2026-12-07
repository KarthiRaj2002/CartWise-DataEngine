CREATE TABLE IF NOT EXISTS price_observations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    product_id BIGINT NOT NULL
        REFERENCES products(id) ON DELETE CASCADE,

    retailer_id BIGINT NOT NULL
        REFERENCES retailers(id) ON DELETE CASCADE,

    pincode VARCHAR(10) NOT NULL,

    selling_price NUMERIC(12, 2) NOT NULL,
    mrp NUMERIC(12, 2),

    discount_amount NUMERIC(12, 2),

    is_available BOOLEAN DEFAULT TRUE,

    source VARCHAR(100) NOT NULL,
    source_reference TEXT,

    verification_status VARCHAR(20) NOT NULL DEFAULT 'pending',

    reviewed_at TIMESTAMPTZ,
    verification_note TEXT,

    observed_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_selling_price
        CHECK (selling_price >= 0),

    CONSTRAINT chk_mrp
        CHECK (mrp IS NULL OR mrp >= 0),

    CONSTRAINT chk_discount
        CHECK (discount_amount IS NULL OR discount_amount >= 0)
);

CREATE INDEX IF NOT EXISTS idx_price_observations_product
ON price_observations (product_id);

CREATE INDEX IF NOT EXISTS idx_price_observations_retailer
ON price_observations (retailer_id);

CREATE INDEX IF NOT EXISTS idx_price_observations_pincode
ON price_observations (pincode);

CREATE INDEX IF NOT EXISTS idx_price_observations_observed_at
ON price_observations (observed_at DESC);

CREATE INDEX IF NOT EXISTS idx_price_observations_product_retailer_pincode
ON price_observations (product_id, retailer_id, pincode);