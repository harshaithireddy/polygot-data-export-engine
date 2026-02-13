#!/bin/bash
set -e

psql -U user -d exports_db <<EOF

CREATE TABLE IF NOT EXISTS records (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    name VARCHAR(255) NOT NULL,
    value DECIMAL(18,4) NOT NULL,
    metadata JSONB NOT NULL
);

DO \$\$
BEGIN
    IF (SELECT COUNT(*) FROM records) < 10000000 THEN
        TRUNCATE records;
        INSERT INTO records (name, value, metadata)
        SELECT
            'name_' || gs,
            random() * 1000,
            jsonb_build_object(
                'city', 'City_' || (gs % 100),
                'zip', gs,
                'tags', jsonb_build_array('tag1','tag2')
            )
        FROM generate_series(1,10000000) AS gs;
    END IF;
END
\$\$;

EOF
