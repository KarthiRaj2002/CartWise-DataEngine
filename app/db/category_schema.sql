CREATE TABLE IF NOT EXISTS categories (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    name VARCHAR(150) NOT NULL,
    slug VARCHAR(180) NOT NULL UNIQUE,
    description TEXT,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS subcategories (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    category_id BIGINT NOT NULL
        REFERENCES categories(id) ON DELETE RESTRICT,

    name VARCHAR(150) NOT NULL,
    slug VARCHAR(180) NOT NULL,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_subcategory_category_slug
        UNIQUE (category_id, slug),

    CONSTRAINT uq_subcategory_category_name
        UNIQUE (category_id, name)
);

CREATE INDEX IF NOT EXISTS idx_categories_active
ON categories (is_active);

CREATE INDEX IF NOT EXISTS idx_subcategories_category
ON subcategories (category_id);

CREATE INDEX IF NOT EXISTS idx_subcategories_active
ON subcategories (is_active);


-- Add category references to existing products table.
-- Keep the existing category and subcategory text columns
-- for backward compatibility.

ALTER TABLE products
ADD COLUMN IF NOT EXISTS category_id BIGINT
REFERENCES categories(id) ON DELETE RESTRICT;

ALTER TABLE products
ADD COLUMN IF NOT EXISTS subcategory_id BIGINT
REFERENCES subcategories(id) ON DELETE RESTRICT;

CREATE INDEX IF NOT EXISTS idx_products_category_id
ON products (category_id);

CREATE INDEX IF NOT EXISTS idx_products_subcategory_id
ON products (subcategory_id);
