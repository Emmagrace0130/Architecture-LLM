import os
import pathlib
import tempfile

# Configure the environment BEFORE any app import, so tests never touch the real
# dev database and a known seed login exists. conftest is imported before test
# modules, and app.main binds settings at import time.
_tmp_db = pathlib.Path(tempfile.mkdtemp()) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_tmp_db}"
os.environ["AUTH_SECRET_KEY"] = "test-secret-key-at-least-32-bytes-long-000"
os.environ["AUTH_BOOTSTRAP_EMAIL"] = "tester@example.com"
os.environ["AUTH_BOOTSTRAP_PASSWORD"] = "s3cret-pw"
