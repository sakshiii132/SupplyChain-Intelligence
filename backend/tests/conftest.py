import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy.engine import make_url

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"

sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import get_settings  # noqa: E402

TEST_DATABASE_NAME = "supplychain_test_db"

development_url = make_url(get_settings().database_url)
test_url = development_url.set(database=TEST_DATABASE_NAME)

if test_url.database == development_url.database:
    raise RuntimeError("Tests cannot use the development database.")

test_database_url = test_url.render_as_string(hide_password=False)

os.environ["DATABASE_URL"] = test_database_url
os.environ["PYTHONPATH"] = str(BACKEND_DIR)

get_settings.cache_clear()

print("TEST DATABASE SELECTED:", TEST_DATABASE_NAME)

subprocess_env = os.environ.copy()
subprocess_env["DATABASE_URL"] = test_database_url
subprocess_env["PYTHONPATH"] = str(BACKEND_DIR)

subprocess.run(
    [sys.executable, "-m", "alembic", "upgrade", "head"],
    cwd=PROJECT_ROOT,
    env=subprocess_env,
    check=True,
)


@pytest.fixture(scope="session", autouse=True)
def verify_test_database():
    from app.core.database import engine

    actual_database = engine.url.database

    if actual_database != TEST_DATABASE_NAME:
        raise RuntimeError(
            f"Unsafe test database: {actual_database!r}. "
            f"Expected {TEST_DATABASE_NAME!r}."
        )

    print("VERIFIED APPLICATION DATABASE:", actual_database)

    yield

    engine.dispose()
