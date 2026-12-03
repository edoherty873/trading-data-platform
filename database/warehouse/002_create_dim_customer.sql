CREATE TABLE dw.dim_customer (
	customer_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	customer_id	INTEGER NOT NULL,
	company_name	VARCHAR(100) NOT NULL,
	country	VARCHAR(50),
	is_active	BOOLEAN NOT NULL,
	customer_created_at	TIMESTAMP NOT NULL,
	dw_loaded_at	TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	effective_from	TIMESTAMP NOT NULL,
	effective_to	TIMESTAMP,
	is_current	BOOLEAN NOT NULL,

	CONSTRAINT chk_dim_customer_dates
	    CHECK (
	        effective_to IS NULL
	        OR effective_to > effective_from
	    ),

	CONSTRAINT chk_dim_customer_current
	    CHECK (
	        (is_current = TRUE AND effective_to IS NULL)
	        OR
	        (is_current = FALSE AND effective_to IS NOT NULL)
	    )
);

CREATE UNIQUE INDEX ux_dim_customer_current
ON dw.dim_customer (customer_id)
WHERE is_current = TRUE;