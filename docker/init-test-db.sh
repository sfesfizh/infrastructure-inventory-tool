#!/bin/bash
set -e

# Create the test database on the same postgres instance
# Note: "user" is a reserved keyword in PostgreSQL, so we quote it with double quotes
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
    -c "CREATE DATABASE inventory_test;" \
    -c "GRANT ALL PRIVILEGES ON DATABASE inventory_test TO \"${POSTGRES_USER}\";"