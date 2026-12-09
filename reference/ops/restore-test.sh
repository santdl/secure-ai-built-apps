#!/usr/bin/env bash
# Restore test, recommended quarterly (ENV-31, HRD-31).
#
# Restores an encrypted backup into a throwaway PostgreSQL container and
# checks that the expected tables exist and contain rows. A backup that has
# never been restored is a hope, not a backup.
#
# Run on a workstation that holds the age private key, not on the server.
#
# Usage: restore-test.sh <backup.dump.age> <age-identity-file> <table> [<table>...]
set -euo pipefail

if [ "$#" -lt 3 ]; then
    echo "usage: $0 <backup.dump.age> <age-identity-file> <table> [<table>...]" >&2
    exit 2
fi

backup="$1"
identity="$2"
shift 2

container="restore-test-$$"
password="$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9')"
started="$(date +%s)"

trap 'docker rm --force "$container" >/dev/null 2>&1 || true' EXIT

docker run --detach --name "$container" --network none \
    --env POSTGRES_PASSWORD="$password" postgres:17 >/dev/null

for _ in $(seq 1 30); do
    if docker exec "$container" pg_isready --username postgres >/dev/null 2>&1; then
        break
    fi
    sleep 1
done

docker exec "$container" createdb --username postgres restored
# The dump was taken with --no-owner, so no production role needs to exist.
# Grants to roles that do not exist here are skipped with --no-privileges.
age --decrypt --identity "$identity" "$backup" \
    | docker exec --interactive "$container" \
        pg_restore --username postgres --dbname restored --no-owner --no-privileges --exit-on-error

status=0
for table in "$@"; do
    case "$table" in
        *[!A-Za-z0-9_.]*) echo "invalid table name: $table" >&2; exit 2 ;;
    esac
    rows="$(docker exec "$container" psql --username postgres --dbname restored \
        --tuples-only --no-align --command "SELECT count(*) FROM ${table}")"
    echo "${table}: ${rows} rows"
    if [ "$rows" -eq 0 ]; then
        echo "  WARNING: ${table} is empty" >&2
        status=1
    fi
done

echo "restore took $(( $(date +%s) - started )) seconds"
echo "Record the date, duration and result in the inventory."
exit "$status"
