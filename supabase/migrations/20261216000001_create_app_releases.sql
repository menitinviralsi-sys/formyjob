-- FormyJob — Android APK release metadata (Supabase PostgreSQL)
--
-- Scope:
--   * public.app_releases only.
--   * Does not modify FormyJob application tables (backend Alembic) or the web
--     BFF session schema (web_bff).
--
-- Apply with a privileged/owner role (Supabase SQL Editor or psql) in filename
-- order. The migration is idempotent for repeated execution after a successful
-- run: table, indexes, policies, and trigger use IF NOT EXISTS / DROP IF EXISTS
-- / CREATE OR REPLACE.
--
-- Security model:
--   * anon/authenticated can SELECT only the active, already-published row.
--   * anon/authenticated have no INSERT/UPDATE/DELETE privilege on the table.
--   * service_role (server-side/admin only) manages release metadata.
--
-- Active release invariant:
--   * At most one is_active = true row per platform (partial unique index).
--   * Activating a row automatically deactivates the previous active row in the
--     same transaction (trigger), keeping the switch consistent.

begin;

create table if not exists public.app_releases (
  id uuid primary key default gen_random_uuid(),
  platform text not null default 'android',
  version_code integer not null,
  version_name text not null,
  file_path text not null,
  file_size bigint not null,
  sha256 text not null,
  min_sdk integer not null,
  release_notes text,
  is_active boolean not null default false,
  published_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  constraint app_releases_platform_check
    check (platform = 'android'),
  constraint app_releases_version_code_check
    check (version_code > 0),
  constraint app_releases_version_name_check
    check (char_length(btrim(version_name)) between 1 and 64),
  constraint app_releases_file_path_check
    check (file_path ~ '^releases/[A-Za-z0-9][A-Za-z0-9._-]{0,63}/[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.apk$'),
  constraint app_releases_file_size_check
    check (file_size > 0 and file_size <= 1073741824),
  constraint app_releases_sha256_check
    check (sha256 ~ '^[0-9a-f]{64}$'),
  constraint app_releases_min_sdk_check
    check (min_sdk between 1 and 100),
  constraint app_releases_release_notes_check
    check (release_notes is null or char_length(release_notes) <= 5000)
);

comment on table public.app_releases is
  'Published Android APK release metadata served by the FormyJob website.';

create unique index if not exists app_releases_platform_version_code_key
  on public.app_releases (platform, version_code);

create unique index if not exists app_releases_platform_version_name_key
  on public.app_releases (platform, version_name);

create unique index if not exists app_releases_platform_file_path_key
  on public.app_releases (platform, file_path);

create unique index if not exists app_releases_one_active_platform_idx
  on public.app_releases (platform)
  where is_active = true;

-- Atomic active-release switch. Runs before the row is written so the partial
-- unique index sees only one active row. Non-active rows are unaffected.
create or replace function public.app_releases_deactivate_previous_active()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if new.is_active then
    update public.app_releases
       set is_active = false
     where platform = new.platform
       and is_active = true
       and id <> new.id;
  end if;

  return new;
end;
$$;

revoke all on function public.app_releases_deactivate_previous_active()
  from public, anon, authenticated;
grant execute on function public.app_releases_deactivate_previous_active()
  to service_role;

drop trigger if exists app_releases_deactivate_previous_active_trigger
  on public.app_releases;

create trigger app_releases_deactivate_previous_active_trigger
before insert or update on public.app_releases
for each row
execute function public.app_releases_deactivate_previous_active();

-- Row Level Security: public visitors only read active/published metadata.
alter table public.app_releases enable row level security;

revoke all on table public.app_releases from public, anon, authenticated;
grant select on table public.app_releases to anon, authenticated;
grant all on table public.app_releases to service_role;

drop policy if exists "Public reads active published app releases"
  on public.app_releases;

create policy "Public reads active published app releases"
  on public.app_releases
  for select
  to anon, authenticated
  using (is_active is true and published_at <= now());

notify pgrst, 'reload schema';

commit;
