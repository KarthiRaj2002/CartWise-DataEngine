
ALTER TABLE price_observations
ADD CONSTRAINT chk_price_observation_source
CHECK (
    source IN (
        'manual_test',
        'retailer_api',
        'community_report',
        'admin_verified'
    )
);
