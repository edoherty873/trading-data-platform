INSERT INTO dw.dim_date (
date_key,
full_date,
day_of_week_number,
day_name,
day_of_month,
day_of_year,
week_of_year,
month_number,
month_name,
quarter_number,
year_number,
is_weekend
)
SELECT
TO_CHAR(generated_date::DATE,'YYYYMMDD')::INT as date_key,
generated_date::DATE as full_date,
EXTRACT(ISODOW from generated_date::DATE)::INT as day_of_week_number,
TO_CHAR(generated_date::DATE, 'FMDay') as day_name,
EXTRACT(DAY from generated_date::DATE)::INT as day_of_month,
EXTRACT(DOY from generated_date::DATE)::INT as day_of_year,
EXTRACT(WEEK from generated_date::DATE)::INT as week_of_year,
EXTRACT(MONTH from generated_date::DATE)::INT as month_number,
TO_CHAR(generated_date::DATE, 'FMMonth') as month_name,
EXTRACT(QUARTER from generated_date::DATE)::INT as quarter_number,
EXTRACT(YEAR from generated_date::DATE)::INT as year_number,
(EXTRACT(ISODOW from generated_date::DATE)::INT IN (6,7)) as is_weekend
from generate_series(
    '2020-01-01'::DATE,
    '2035-12-31'::DATE,
    '1 day'::INTERVAL
) as generated_date;