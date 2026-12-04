
import pytest
import database.db as database


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """
    Create a separate temporary database for every test.
    The original business.db will not be modified.
    """

    test_db_path = tmp_path / "business_test.db"

    # Redirect database operations to the temporary location
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "DB_PATH", test_db_path)

    # Create tables and insert sample products
    database.init_db()
    database.seed_products()

    return test_db_path
