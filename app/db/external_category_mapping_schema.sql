
CREATE TABLE IF NOT EXISTS external_category_mappings (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source VARCHAR(50) NOT NULL,
    external_category VARCHAR(255) NOT NULL,
    normalized_external_category VARCHAR(255) NOT NULL,

    category_id BIGINT NOT NULL
        REFERENCES categories(id) ON DELETE RESTRICT,

    subcategory_id BIGINT
        REFERENCES subcategories(id) ON DELETE RESTRICT,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_external_category_mapping
        UNIQUE (source, normalized_external_category)
);

CREATE INDEX IF NOT EXISTS idx_external_category_mapping_category
ON external_category_mappings(category_id);

CREATE INDEX IF NOT EXISTS idx_external_category_mapping_subcategory
ON external_category_mappings(subcategory_id);

CREATE INDEX IF NOT EXISTS idx_external_category_mapping_active
ON external_category_mappings(is_active);
