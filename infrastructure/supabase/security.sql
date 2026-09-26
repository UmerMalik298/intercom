-- Run once in Supabase SQL Editor before setting AUTH_REQUIRED=true.
-- The backend uses the service-role key; never expose that key to a browser.

create type public.intercom_role as enum ('admin', 'technician');

create table if not exists public.intercom_profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  display_name text not null,
  role public.intercom_role not null default 'technician',
  enabled boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.intercom_room_assignments (
  user_id uuid not null references public.intercom_profiles(user_id) on delete cascade,
  room_name text not null references public.rooms(name) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, room_name)
);

create table if not exists public.intercom_devices (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  room_name text not null references public.rooms(name) on delete cascade,
  api_key_hash text not null unique,
  enabled boolean not null default true,
  created_at timestamptz not null default now(),
  last_seen_at timestamptz
);

create table if not exists public.intercom_audit_log (
  id bigint generated always as identity primary key,
  actor_id text not null,
  actor_role text not null,
  action text not null,
  room_name text,
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

alter table public.intercom_profiles enable row level security;
alter table public.intercom_room_assignments enable row level security;
alter table public.intercom_devices enable row level security;
alter table public.intercom_audit_log enable row level security;

-- No browser policies are created intentionally. All access goes through the
-- backend service-role client after it validates the Supabase access token.

-- After creating a user in Supabase Authentication, register an administrator:
-- insert into public.intercom_profiles (user_id, display_name, role)
-- values ('USER_UUID', 'Intercom Administrator', 'admin');

-- Register a technician and assign rooms:
-- insert into public.intercom_profiles (user_id, display_name, role)
-- values ('USER_UUID', 'MRI Technician 1', 'technician');
-- insert into public.intercom_room_assignments (user_id, room_name)
-- values ('USER_UUID', 'room-1'), ('USER_UUID', 'room-2');

-- Generate a patient device key locally, store only its SHA-256 hash here:
-- python -c "import hashlib,secrets; k=secrets.token_urlsafe(32); print('KEY=',k); print('HASH=',hashlib.sha256(k.encode()).hexdigest())"
-- insert into public.intercom_devices (name, room_name, api_key_hash)
-- values ('Room 1 Patient Endpoint', 'room-1', 'GENERATED_HASH');
