CREATE TABLE IF NOT EXISTS retailers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    retailer_name VARCHAR(150) NOT NULL UNIQUE,
    retailer_code VARCHAR(50) NOT NULL UNIQUE,

    website_url TEXT,

    description TEXT,

    is_active BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS retailer_serviceable_pincodes (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    retailer_id BIGINT NOT NULL
        REFERENCES retailers(id) ON DELETE CASCADE,

    pincode VARCHAR(10) NOT NULL,

    is_serviceable BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (retailer_id, pincode)
);

CREATE INDEX IF NOT EXISTS idx_retailers_name
ON retailers (retailer_name);

CREATE INDEX IF NOT EXISTS idx_retailer_pincodes
ON retailer_serviceable_pincodes (pincode);

CREATE INDEX IF NOT EXISTS idx_retailer_serviceability
ON retailer_serviceable_pincodes (retailer_id, pincode, is_serviceable);