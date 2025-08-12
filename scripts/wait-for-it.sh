#!/bin/sh
# wait-for-it.sh: wait for a host and port to be available before executing a command

set -e

host="$1"
shift
port="$1"
shift
cmd="$@"

# Wait for the port to be open
until nc -z "$host" "$port"; do
  >&2 echo "Postgres is unavailable - sleeping"
  sleep 1
done

>&2 echo "Postgres is up - executing command"
exec $cmd
