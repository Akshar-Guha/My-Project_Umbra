#!/bin/sh

# Ensure the application's root directory is in the Python path.
export PYTHONPATH=/app:$PYTHONPATH

# Execute the command passed to the script
exec "$@"
