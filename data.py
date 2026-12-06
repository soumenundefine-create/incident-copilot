RUNBOOKS = {
    "RB-REP-001": {
        "title": "Daily Policy Report Job Failure",
        "symptoms": ["Daily policy report failed", "DB connection timeout", "exit code 13"],
        "pre_checks": "Verify database status is HEALTHY and no duplicate output file exists for today.",
        "allowed_action": "retry_report_job",
        "risk_level": "LOW (Allow-listed after human approval)"
    }
}

SERVER_LOGS = [
    "2026-12-06 02:14:01 INFO  [ReportingService] Starting job: daily_policy_report",
    "2026-12-06 02:14:45 WARN  [DBPool] Connection latency high (4200ms) on replica-db-02",
    "2026-12-06 02:15:02 ERROR [ReportingService] Job failed with exit code 13: DB connection timeout",
    "2026-12-06 02:18:00 INFO  [DBPool] Replica-db-02 connection restored. Health: HEALTHY"
]

SYSTEM_STATE = {
    "job_name": "daily_policy_report",
    "job_status": "FAILED",
    "db_health": "HEALTHY",
    "duplicate_output_exists": False,
    "retry_count": 0,
    "audit_trail": []
}
