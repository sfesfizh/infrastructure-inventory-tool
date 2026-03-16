import pytest
import os
import psycopg
from fastapi.testclient import TestClient
from app.main import app, pool, prepare_database

# Use the DSN from environment
# Default to local settings for debugging outside Docker
DB_DSN = os.getenv("DB_DSN", "postgresql://user:password@localhost:5432/inventory_test")


def cleanup_test_database():
    """
    Clean up the test database by dropping all tables.
    Called after the entire test session completes.
    """
    try:
        with psycopg.connect(DB_DSN) as conn:
            with conn.cursor() as cur:
                # Drop all tables in the test database
                cur.execute("""
                    DROP TABLE IF EXISTS servers CASCADE;
                """)
                conn.commit()
        print("\n✓ Test database 'inventory_test' cleaned up successfully.")
    except Exception as e:
        print(f"\n⚠ Warning: Could not clean up test database. Error: {e}")


@pytest.fixture(scope="session")
def client():
    """
    Creates a TestClient instance that persists for the entire test session.
    Opens the connection pool and prepares the database using main.py's prepare_database function.
    """
    pool.open()
    prepare_database()
    try:
        yield TestClient(app)
    finally:
        pool.close()
        # Clean up the test database after all tests complete
        cleanup_test_database()

@pytest.fixture(scope="function", autouse=True)
def clean_db(request):
    """
    Automatically runs before each test function to clean the database.
    This ensures every test starts with an empty table.
    
    We skip this for CLI tests (which are mocked) to avoid unnecessary DB connections.
    """
    if "cli" in request.module.__name__:
        yield
        return

    # Connect to the test DB and wipe data
    # We use a separate synchronous connection for the teardown
    try:
        with psycopg.connect(DB_DSN) as conn:
            with conn.cursor() as cur:
                # RESTART IDENTITY resets the serial ID counter to 1
                cur.execute("TRUNCATE TABLE servers RESTART IDENTITY;")
    except Exception as e:
        print(f"Warning: Could not clean database. Error: {e}")
    
    yield

# --- CLI Specific Fixtures ---

@pytest.fixture
def mock_server_data():
    """Shared mock data for CLI tests."""
    return {
        "id": 1,
        "hostname": "test-srv-01",
        "ip_address": "192.168.1.50",
        "state": "active",
        "datacenter": "us-east-1",
        "cpu_cores": 8,
        "ram_gb": 32,
        "owner": "test-owner",
    }

@pytest.fixture
def created_server(client, mock_server_data):
    """Create a server and return the response data."""
    response = client.post("/servers", json=mock_server_data)
    return response.json()