# tinybird_server reads this file (see server.sh). OpenStatus only ingests
# through the Events API and queries pipes, so unused file import, cloud sync
# and sink workers stay off, along with the internal tracer and query_log
# poller that otherwise write millions of /ping spans and ops-log rows.
# Keep branching_workers enabled because `tb deploy` runs on that queue.
def conf(settings):
    return {
        "csv_workers": 0,
        "import_workers": 0,
        "import_parquet_workers": 0,
        "copy_workers": 0,
        "copy_ondemand_workers": 0,
        "populate_ondemand_workers": 0,
        "sink_workers": 0,
        "dynamodb_sync_workers": 0,
        "dynamodb_sample_workers": 0,
        "s3_sync_workers": 0,
        "gcs_sync_workers": 0,
        "replace_executor_max_workers": 2,
        "enable_tracing": False,
        "track_query_log": False,
        "datasources_ops_log_sleep_time": 3600.0,
    }
