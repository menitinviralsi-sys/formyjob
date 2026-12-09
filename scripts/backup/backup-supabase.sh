#!/usr/bin/env bash
set -euo pipefail

: "${SUPABASE_BACKUP_DATABASE_URL:?SUPABASE_BACKUP_DATABASE_URL is required}"
: "${SUPABASE_CA_CERT:?SUPABASE_CA_CERT is required}"
: "${AGE_PUBLIC_KEY:?AGE_PUBLIC_KEY is required}"
: "${GH_TOKEN:?GH_TOKEN is required}"
: "${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is required}"

release_tag="${BACKUP_RELEASE_TAG:-db-backups}"
retention_backups="${RETENTION_BACKUPS:-14}"
label="${BACKUP_LABEL:-tuntas-staging}"

case "$SUPABASE_BACKUP_DATABASE_URL" in
  postgresql://*) ;;
  *)
    echo "SUPABASE_BACKUP_DATABASE_URL must use the libpq postgresql:// scheme" >&2
    exit 1
    ;;
esac

case "$SUPABASE_BACKUP_DATABASE_URL" in
  *sslmode=verify-full*) ;;
  *)
    echo "SUPABASE_BACKUP_DATABASE_URL must include sslmode=verify-full" >&2
    exit 1
    ;;
esac

if [[ "$SUPABASE_BACKUP_DATABASE_URL" == *"sslrootcert="* ]]; then
  echo "SUPABASE_BACKUP_DATABASE_URL must not include sslrootcert; use SUPABASE_CA_CERT" >&2
  exit 1
fi

if ! [[ "$retention_backups" =~ ^[1-9][0-9]*$ ]]; then
  echo "RETENTION_BACKUPS must be a positive integer" >&2
  exit 1
fi

timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
dump_name="${label}-${timestamp}.dump"
asset_name="${dump_name}.age"
checksum_name="${asset_name}.sha256"

workdir="$(mktemp -d)"
cleanup() {
  shred -u "$workdir/$dump_name" 2>/dev/null || true
  shred -u "$workdir/age-identity.txt" 2>/dev/null || true
  rm -rf "$workdir"
}
trap cleanup EXIT

ca_file="$workdir/supabase-ca.crt"
printf '%s\n' "$SUPABASE_CA_CERT" > "$ca_file"
chmod 600 "$ca_file"

age_recipient="$(printf '%s' "$AGE_PUBLIC_KEY" | tr -d '[:space:]')"
if [[ -z "$age_recipient" ]]; then
  echo "AGE_PUBLIC_KEY is empty after normalization" >&2
  exit 1
fi

echo "Starting consistent PostgreSQL export"
docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v "$workdir:/work" \
  -v "$ca_file:/certs/supabase-ca.crt:ro" \
  -e PGSSLMODE=verify-full \
  -e PGSSLROOTCERT=/certs/supabase-ca.crt \
  postgres:19 \
  pg_dump "$SUPABASE_BACKUP_DATABASE_URL" \
    --format=custom \
    --schema=public \
    --no-owner \
    --no-privileges \
    --file="/work/$dump_name"

echo "Encrypting export before upload"
age -r "$age_recipient" \
  -o "$workdir/$asset_name" \
  "$workdir/$dump_name"

shred -u "$workdir/$dump_name"

(
  cd "$workdir"
  sha256sum "$asset_name" > "$checksum_name"
)

encrypted_sha256="$(cut -d' ' -f1 "$workdir/$checksum_name")"
encrypted_size="$(stat -c%s "$workdir/$asset_name")"

if ! gh release view "$release_tag" >/dev/null 2>&1; then
  gh release create "$release_tag" \
    --title "Encrypted database backups" \
    --notes "Private encrypted PostgreSQL backups. Download requires repository access and the age private key."
fi

echo "Uploading encrypted export and checksum"
gh release upload "$release_tag" \
  "$workdir/$asset_name" \
  "$workdir/$checksum_name" \
  --clobber

verify_dir="$workdir/verify"
mkdir -p "$verify_dir"
downloaded=false
for _ in 1 2 3 4 5; do
  if gh release download "$release_tag" \
    --pattern "$asset_name" \
    --pattern "$checksum_name" \
    --dir "$verify_dir" >/dev/null 2>&1; then
    downloaded=true
    break
  fi
  sleep 2
done
if [[ "$downloaded" != "true" ]]; then
  echo "Uploaded backup could not be downloaded for checksum verification" >&2
  exit 1
fi
(
  cd "$verify_dir"
  sha256sum -c "$checksum_name"
)

keep_assets=$((retention_backups * 2))
retention_filter='.assets | map(select(.name | startswith("'"$label"'-"))) | sort_by(.createdAt) | reverse | .['"$keep_assets"':] | .[] | [.id, .name] | @tsv'
gh release view "$release_tag" --json assets --jq "$retention_filter" |
while IFS=$'\t' read -r asset_id asset_label; do
  [[ -n "$asset_id" ]] || continue
  gh api -X DELETE "repos/$GITHUB_REPOSITORY/releases/assets/$asset_id" >/dev/null
  echo "Deleted expired backup asset: $asset_label"
done

echo "Encrypted backup uploaded and checksum verified"
echo "Asset: $asset_name"
echo "Encrypted bytes: $encrypted_size"
echo "SHA-256: $encrypted_sha256"
