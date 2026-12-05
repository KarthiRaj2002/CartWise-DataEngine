CREATE TABLE IF NOT EXISTS products (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    barcode VARCHAR(50) UNIQUE,
    product_name VARCHAR(255) NOT NULL,
    brand VARCHAR(150),

    category VARCHAR(150),
    subcategory VARCHAR(150),

    quantity_value NUMERIC(12, 3),
    quantity_unit VARCHAR(30),

    image_url TEXT,

    source VARCHAR(100),
    source_product_id VARCHAR(150),

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_products_name
ON products (product_name);

CREATE INDEX IF NOT EXISTS idx_products_brand
ON products (brand);

CREATE INDEX IF NOT EXISTS idx_products_category
ON products (category);