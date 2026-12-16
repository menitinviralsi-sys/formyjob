-- FormyJob — Android APK release storage bucket (Supabase Storage)
--
-- Scope:
--   * Bucket android-releases (public read for APK downloads).
--   * storage.objects policies scoped to this bucket.
--
-- Apply after 20261216000001_create_app_releases.sql with a privileged/owner
-- role (Supabase SQL Editor or psql). Idempotent for repeated execution.
--
-- Security model:
--   * Public visitors may read/download objects in android-releases.
--   * anon/authenticated have no INSERT/UPDATE/DELETE access to objects. The
--     restrictive policies deny writes even if the project has other broad
--     permissive storage policies.
--   * Upload, replacement, and deletion happen only through the Supabase
--     Dashboard or a server-side/admin process using service_role. Never place
--     a service_role key in the website, browser, NEXT_PUBLIC_* variable, or Git.

begin;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'android-releases',
  'android-releases',
  true,
  1073741824,
  array[
    'application/vnd.android.package-archive',
    'application/octet-stream',
    'application/apk'
  ]
)
on conflict (id) do update
set name = excluded.name,
    public = excluded.public,
    file_size_limit = excluded.file_size_limit,
    allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "Public reads Android release APK objects"
  on storage.objects;

create policy "Public reads Android release APK objects"
  on storage.objects
  for select
  to anon, authenticated
  using (bucket_id = 'android-releases');

drop policy if exists "Deny anon and authenticated Android release inserts"
  on storage.objects;

create policy "Deny anon and authenticated Android release inserts"
  on storage.objects
  as restrictive
  for insert
  to anon, authenticated
  with check (false);

drop policy if exists "Deny anon and authenticated Android release updates"
  on storage.objects;

create policy "Deny anon and authenticated Android release updates"
  on storage.objects
  as restrictive
  for update
  to anon, authenticated
  using (false)
  with check (false);

drop policy if exists "Deny anon and authenticated Android release deletes"
  on storage.objects;

create policy "Deny anon and authenticated Android release deletes"
  on storage.objects
  as restrictive
  for delete
  to anon, authenticated
  using (false);

commit;
