"""Settings (fictional demo). Values are deliberately fake and deliberately hard-coded."""
import os

DB_PATH = "/var/lib/tallybridge/app.db"

# FLAW: hard-coded password
ADMIN_PASSWORD = "FAKE-Zq7LmP2xVt9Rk4Hw"

# FLAW: connection string carrying a username and password
REPORTING_DB_URL = "postgresql://tb_reporting:FAKE-Ny6Qd3Ws8Bx5Jc1@reports.internal.invalid:5432/reporting"

# SAFE LOOKALIKE: secret read from the environment
SIGNING_KEY = os.environ.get("TB_SIGNING_KEY", "")
