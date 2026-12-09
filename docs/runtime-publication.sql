-- Apply only after security review; no private editorial tables exposed.
begin;
create table public.navvyasignal_runtime_snapshot (
  id integer primary key check (id = 1),
  payload text not null check (octet_length(payload) <= 8388608),
  digest text not null check (digest ~ '^[0-9a-f]{64}$'),
  updated_at timestamptz not null default now()
);
alter table public.navvyasignal_runtime_snapshot enable row level security;
revoke all on public.navvyasignal_runtime_snapshot from public, anon, authenticated;
grant select on public.navvyasignal_runtime_snapshot to anon, authenticated;
create policy approved_snapshot_read on public.navvyasignal_runtime_snapshot for select to anon, authenticated using (id = 1);
grant usage on schema public to navvyasignal_v3_delivery;
grant select, insert, update on public.navvyasignal_runtime_snapshot to navvyasignal_v3_delivery;
create policy delivery_read on public.navvyasignal_runtime_snapshot for select to navvyasignal_v3_delivery using (id = 1);
create policy delivery_insert on public.navvyasignal_runtime_snapshot for insert to navvyasignal_v3_delivery with check (id = 1);
create policy delivery_update on public.navvyasignal_runtime_snapshot for update to navvyasignal_v3_delivery using (id = 1) with check (id = 1);
commit;
