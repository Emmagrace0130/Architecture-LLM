import os
import pathlib
import tempfile

# Point the app at a throwaway SQLite DB BEFORE any app import, so tests never
# touch the real dev database. conftest is imported before test modules.
_tmp_db = pathlib.Path(tempfile.mkdtemp()) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_tmp_db}"
