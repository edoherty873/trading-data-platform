CREATE ROLE reporting_reader NOLOGIN;

GRANT CONNECT
ON DATABASE trading_warehouse
TO reporting_reader;

GRANT USAGE
ON SCHEMA reporting
TO reporting_reader;

GRANT SELECT
ON ALL TABLES IN SCHEMA reporting
TO reporting_reader;

ALTER DEFAULT PRIVILEGES
IN SCHEMA reporting
GRANT SELECT ON TABLES
TO reporting_reader;

REVOKE CONNECT
ON DATABASE trading_operations
FROM PUBLIC;

GRANT CONNECT
ON DATABASE trading_operations
TO postgres;
