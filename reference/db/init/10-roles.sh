#!/bin/sh
# Runs once, when the PostgreSQL container initializes an empty data
# directory. Creates the runtime role the application connects with.
#
# The runtime role is not a superuser, does not own the schema and cannot
# bypass row-level security (ENV-16). Its password comes from the environment
# and is never written to a file in the repository (ENV-19).
set -eu

: "${APP_RUNTIME_PASSWORD:?APP_RUNTIME_PASSWORD must be set}"

psql -v ON_ERROR_STOP=1 \
     -v runtime_password="$APP_RUNTIME_PASSWORD" \
     --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
CREATE ROLE app_runtime LOGIN
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS
    PASSWORD :'runtime_password';
SQL

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
     --file /docker-entrypoint-initdb.d/schema/001_schema.sql
