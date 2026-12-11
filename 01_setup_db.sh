#!/usr/bin/env bash
echo "Welcome to the database setup script!"

echo "Checking if Docker is installed..."
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker first." >&2
    exit 1
fi

echo "Checking if docker is running..."
if ! docker info > /dev/null 2>&1; then
    echo "Error: Docker is not running. Start Docker Desktop first." >&2
    exit 1
fi

echo "Starting the database container..."
if ! docker compose up -d --wait db; then
    echo "Error: database container failed to start." >&2
    exit 1
fi

echo "Running initial database setup..."
if ! docker compose exec -T db psql -U postgres -d app -v ON_ERROR_STOP=1 -f - < db/1_create_tables.sql; then
    echo "Error: running 1_create_tables.sql failed." >&2
    exit 1
fi
echo "Database setup completed successfully!"