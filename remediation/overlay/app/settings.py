"""Settings (fictional demo). Remediated version: secrets come from the environment."""
import os

DB_PATH = "/var/lib/tallybridge/app.db"

# FIXED: read from the environment
ADMIN_PASSWORD = os.environ.get("TB_ADMIN_PASSWORD", "")
REPORTING_DB_URL = os.environ.get("TB_REPORTING_DB_URL", "")
SIGNING_KEY = os.environ.get("TB_SIGNING_KEY", "")
