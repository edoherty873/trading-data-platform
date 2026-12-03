CREATE TABLE dw.dim_account (
    account_key	INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id	INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    account_no	VARCHAR(30) NOT NULL,
    account_type	VARCHAR(30) NOT NULL,
    currency	VARCHAR(3) NOT NULL,
    is_active	BOOLEAN NOT NULL,
    account_created_at	TIMESTAMP NOT NULL,
    dw_loaded_at	TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    effective_from	TIMESTAMP NOT NULL,
    effective_to	TIMESTAMP,
    is_current	BOOLEAN NOT NULL
);

CREATE UNIQUE INDEX uq_dim_account_current
	    ON dw.dim_account(account_id)
        WHERE is_current = TRUE;
