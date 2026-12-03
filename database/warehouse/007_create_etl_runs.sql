CREATE TABLE audit.etl_runs (

    warehouse_run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pipeline_name VARCHAR(100) NOT NULL,
    load_type VARCHAR(20) NOT NULL,
    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'RUNNING',
    rows_read INTEGER NOT NULL DEFAULT 0 ,
    rows_inserted INTEGER NOT NULL DEFAULT 0,
    rows_updated INTEGER NOT NULL DEFAULT 0,
    rows_skipped INTEGER NOT NULL DEFAULT 0,
    error_message TEXT,


    CONSTRAINT chk_audit_etl_runs
        CHECK (
            (load_type IN ('INITIAL','INCREMENTAL'))
            AND (status IN ('RUNNING','SUCCEEDED','FAILED'))
            AND (rows_read >= 0)
            AND (rows_inserted >= 0)
            AND (rows_updated >= 0)
            AND (rows_skipped >= 0)
            AND ( finished_at IS NULL OR finished_at >= started_at)
        )
);