#!/usr/bin/env bash
set -euo pipefail

: "${AGE_IDENTITY:?AGE_IDENTITY is required}"
: "${GH_TOKEN:?GH_TOKEN is required}"
: "${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is required}"

release_tag="${BACKUP_RELEASE_TAG:-db-backups}"
requested_asset="${1:-}"
restore_host="${RESTORE_DB_HOST:-127.0.0.1}"
restore_port="${RESTORE_DB_PORT:-5432}"
restore_user="${RESTORE_DB_USER:-postgres}"
restore_database="${RESTORE_DB_NAME:-postgres}"

case "$restore_host" in
  127.0.0.1|localhost) ;;
  *)
    echo "Restore is restricted to an isolated local PostgreSQL target" >&2
    exit 1
    ;;
esac

if [[ -z "$requested_asset" ]]; then
  requested_asset="$(
    gh release view "$release_tag" --json assets --jq \
      '.assets | map(select(.name | endswith(".dump.age"))) | sort_by(.createdAt) | reverse | .[0].name'
  )"
fi

if [[ -z "$requested_asset" || "$requested_asset" != *.dump.age ]]; then
  echo "A backup asset ending in .dump.age is required" >&2
  exit 1
fi

checksum_name="${requested_asset}.sha256"
dump_name="${requested_asset%.age}"

workdir="$(mktemp -d)"
cleanup() {
  shred -u "$workdir/$dump_name" 2>/dev/null || true
  shred -u "$workdir/age-identity.txt" 2>/dev/null || true
  rm -rf "$workdir"
}
trap cleanup EXIT

download_dir="$workdir/download"
mkdir -p "$download_dir"
gh release download "$release_tag" \
  --pattern "$requested_asset" \
  --pattern "$checksum_name" \
  --dir "$download_dir"
(
  cd "$download_dir"
  sha256sum -c "$checksum_name"
)

identity_file="$workdir/age-identity.txt"
printf '%s\n' "$AGE_IDENTITY" > "$identity_file"
chmod 600 "$identity_file"

age -d -i "$identity_file" \
  -o "$workdir/$dump_name" \
  "$download_dir/$requested_asset"
shred -u "$identity_file"

echo "Restoring into the isolated local PostgreSQL target"
docker run --rm \
  --user "$(id -u):$(id -g)" \
  --network host \
  -v "$workdir:/work:ro" \
  postgres:19 \
  pg_restore \
    --clean \
    --if-exists \
    --no-owner \
    --no-privileges \
    --host="$restore_host" \
    --port="$restore_port" \
    --username="$restore_user" \
    --dbname="$restore_database" \
    "/work/$dump_name"

revision="$(
  docker run --rm \
    --user "$(id -u):$(id -g)" \
    --network host \
    postgres:19 \
    psql \
      --host="$restore_host" \
      --port="$restore_port" \
      --username="$restore_user" \
      --dbname="$restore_database" \
      --tuples-only \
      --no-align \
      --command "SELECT version_num FROM alembic_version"
)"
table_count="$(
  docker run --rm \
    --user "$(id -u):$(id -g)" \
    --network host \
    postgres:19 \
    psql \
      --host="$restore_host" \
      --port="$restore_port" \
      --username="$restore_user" \
      --dbname="$restore_database" \
      --tuples-only \
      --no-align \
      --command "SELECT count(*) FROM pg_tables WHERE schemaname = 'public'"
)"

if [[ -z "$revision" ]]; then
  echo "Restored database does not contain an Alembic revision" >&2
  exit 1
fi
if ! [[ "$table_count" =~ ^[1-9][0-9]*$ ]]; then
  echo "Restored database does not contain public tables" >&2
  exit 1
fi

echo "Restore revision: $revision"
echo "Restored public tables: $table_count"
echo "Isolated restore verification completed"
