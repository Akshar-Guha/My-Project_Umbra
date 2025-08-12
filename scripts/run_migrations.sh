#!/bin/bash
set -e

echo "Starting database migrations..."

# Retry mechanism for migrations
max_attempts=3
attempt=0

while [ $attempt -lt $max_attempts ]; do
    attempt=$((attempt+1))
    echo "Migration attempt $attempt of $max_attempts"
    
    if alembic upgrade head; then
        echo "Migrations completed successfully!"
        exit 0
    else
        echo "Migration failed. Retrying in 5 seconds..."
        sleep 5
    fi
done

echo "Failed to complete migrations after $max_attempts attempts."
exit 1 