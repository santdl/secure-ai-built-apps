#!/usr/bin/env bash
# Daily encrypted database backup with an off-site copy (ENV-31).
#
# Runs on the host from cron or a systemd timer. Encrypts with a public key,
# so the server can create backups but cannot read them: the private key is
# kept off the server (HRD-30).
#
# Required environment:
#   BACKUP_DB_CONTAINER   name of the PostgreSQL container
#   BACKUP_DB_NAME        database to dump
#   BACKUP_DB_USER        role allowed to dump it
#   BACKUP_AGE_RECIPIENT  age public key (age1...)
#   BACKUP_REMOTE         rclone destination, for example offsite:company-backups/app
# Optional:
#   BACKUP_DIR            local staging directory (default /var/backups/app)
#   BACKUP_KEEP_LOCAL     local copies to keep (default 7)
#   BACKUP_HEARTBEAT_URL  monitoring URL called on success (ENV-30)
#
# Requires: docker, age (https://age-encryption.org), rclone.
set -euo pipefail
umask 077

: "${BACKUP_DB_CONTAINER:?}" "${BACKUP_DB_NAME:?}" "${BACKUP_DB_USER:?}"
: "${BACKUP_AGE_RECIPIENT:?}" "${BACKUP_REMOTE:?}"

backup_dir="${BACKUP_DIR:-/var/backups/app}"
keep_local="${BACKUP_KEEP_LOCAL:-7}"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
target="${backup_dir}/${BACKUP_DB_NAME}-${stamp}.dump.age"
partial="${target}.partial"

mkdir -p "$backup_dir"
trap 'rm -f "$partial"' EXIT

# Custom format: compressed, restorable with pg_restore. The plaintext dump
# never touches the disk.
docker exec "$BACKUP_DB_CONTAINER" \
    pg_dump --format=custom --no-owner --username "$BACKUP_DB_USER" "$BACKUP_DB_NAME" \
    | age --recipient "$BACKUP_AGE_RECIPIENT" --output "$partial"

# An empty or tiny file means the dump failed even if the pipeline did not.
size="$(stat --format=%s "$partial")"
if [ "$size" -lt 1024 ]; then
    echo "backup is suspiciously small (${size} bytes), aborting" >&2
    exit 1
fi
mv "$partial" "$target"

# Off-site copy. The remote credentials should allow writing new objects but
# not deleting old ones (HRD-28). Retention is enforced by the storage
# provider's lifecycle rules, not from this server.
rclone copy --immutable "$target" "$BACKUP_REMOTE"

# Keep only the most recent local copies.
find "$backup_dir" -name "${BACKUP_DB_NAME}-*.dump.age" -type f -printf '%T@ %p\n' \
    | sort -rn | tail -n "+$((keep_local + 1))" | cut -d' ' -f2- \
    | xargs --no-run-if-empty rm -f

if [ -n "${BACKUP_HEARTBEAT_URL:-}" ]; then
    curl --fail --silent --show-error --max-time 10 "$BACKUP_HEARTBEAT_URL" >/dev/null
fi

echo "backup complete: ${target} (${size} bytes)"
