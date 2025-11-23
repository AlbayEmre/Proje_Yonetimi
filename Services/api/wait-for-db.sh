#!/bin/sh
set -e

host="$1"
port="$2"
shift 2

echo "Waiting for MySQL at $host:$port..."

until nc -z "$host" "$port"; do
  sleep 1
done

echo "MySQL is UP! Starting Django..."

# Eğer ilk argüman "--" ise onu atla
if [ "$1" = "--" ]; then
  shift
fi

exec "$@"
