CREATE TABLE dw.dim_date (
    date_key	INTEGER PRIMARY KEY,
    full_date	DATE NOT NULL UNIQUE,
    day_of_week_number	INTEGER NOT NULL,
    day_name	VARCHAR(9) NOT NULL,
    day_of_month	INTEGER NOT NULL,
    day_of_year	INTEGER NOT NULL,
    week_of_year	INTEGER NOT NULL,
    month_number	INTEGER NOT NULL,
    month_name	VARCHAR(9) NOT NULL,
    quarter_number	INTEGER NOT NULL,
    year_number	INTEGER NOT NULL,
    is_weekend	Boolean NOT NULL,
    dw_loaded_at	TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_dim_date_values
	    CHECK (
	        (day_of_week_number BETWEEN 1 AND 7)
            AND (day_of_month BETWEEN 1 AND 31)
            AND (day_of_year BETWEEN 1 AND 366)
            AND (week_of_year BETWEEN 1 AND 53)
            AND (month_number BETWEEN 1 AND 12)
            AND (quarter_number BETWEEN 1 AND 4)
	    )
);