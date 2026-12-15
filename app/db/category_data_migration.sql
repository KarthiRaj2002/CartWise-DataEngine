BEGIN;

INSERT INTO categories (name, slug)
SELECT DISTINCT
    TRIM(category),
    LOWER(
        REGEXP_REPLACE(
            TRIM(category),
            '[^a-zA-Z0-9]+',
            '-',
            'g'
        )
    )
FROM products
WHERE category IS NOT NULL
  AND TRIM(category) <> ''
ON CONFLICT (slug) DO NOTHING;

-- 2. Create subcategory records under their parent categories.
INSERT INTO subcategories (category_id, name, slug)
SELECT DISTINCT
    c.id,
    TRIM(p.subcategory),
    LOWER(
        REGEXP_REPLACE(
            TRIM(p.subcategory),
            '[^a-zA-Z0-9]+',
            '-',
            'g'
        )
    )
FROM products p
JOIN categories c
    ON LOWER(TRIM(c.name)) = LOWER(TRIM(p.category))
WHERE p.subcategory IS NOT NULL
  AND TRIM(p.subcategory) <> ''
ON CONFLICT (category_id, slug) DO NOTHING;

-- 3. Link existing products to category records.
UPDATE products p
SET category_id = c.id
FROM categories c
WHERE LOWER(TRIM(p.category)) = LOWER(TRIM(c.name))
  AND p.category_id IS NULL;

-- 4. Link existing products to subcategory records.
UPDATE products p
SET subcategory_id = s.id
FROM subcategories s
WHERE s.category_id = p.category_id
  AND LOWER(TRIM(s.name)) = LOWER(TRIM(p.subcategory))
  AND p.subcategory_id IS NULL;

COMMIT;
