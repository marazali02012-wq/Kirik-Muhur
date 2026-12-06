-- YEREL TEST EMÜLASYONU — Supabase değildir. Yalnız yerel PostgreSQL'de çalıştırılır.
-- Supabase'in sağladığı rolleri ve auth.uid() davranışını taklit eder; gerçek
-- Supabase projesine UYGULANMAZ (orada bu nesneler zaten vardır).
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then create role service_role nologin bypassrls; end if;
end $$;

create schema if not exists auth;
create table if not exists auth.users (
  id uuid primary key,
  email text unique,
  created_at timestamptz not null default now()
);

-- Supabase ile aynı kaynak: PostgREST'in doğrulanmış JWT'den yazdığı ayar.
create or replace function auth.uid() returns uuid
language sql stable as $$
  select nullif(
    coalesce(
      current_setting('request.jwt.claim.sub', true),
      (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'sub')
    ), '')::uuid
$$;

grant usage on schema auth to anon, authenticated, service_role;
grant execute on function auth.uid() to anon, authenticated, service_role;

-- Supabase varsayılanını taklit et: public tablolarına anon/authenticated'a geniş yetki.
-- Migration'ın bunları gerçekten geri aldığını test edebilmek için bilerek açıyoruz.
alter default privileges in schema public grant all on tables to anon, authenticated, service_role;
alter default privileges in schema public grant all on sequences to anon, authenticated, service_role;
alter default privileges in schema public grant execute on functions to anon, authenticated, service_role;
grant usage on schema public to anon, authenticated, service_role;
