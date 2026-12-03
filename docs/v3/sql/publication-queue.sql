create table editorial_v3.publication_queue (
 id uuid primary key default gen_random_uuid(),
 revision_id uuid not null references editorial_v3.approvals(revision_id),
 channel text not null check(channel in ('website','rss','linkedin_draft')),
 idempotency_key text not null unique,
 status text not null default 'pending' check(status in ('pending','leased','delivered','failed','cancelled')),
 attempts integer not null default 0 check(attempts>=0),
 next_attempt_at timestamptz not null default now(),
 lease_owner uuid,
 lease_until timestamptz,
 created_at timestamptz not null default now(),
 unique(revision_id,channel)
);
create table editorial_v3.publication_receipts (
 queue_id uuid primary key references editorial_v3.publication_queue(id),
 destination text not null,
 content_hash text not null check(content_hash ~ '^[0-9a-f]{64}$'),
 verified_at timestamptz not null default now()
);
alter table editorial_v3.publication_queue enable row level security;
alter table editorial_v3.publication_receipts enable row level security;
revoke all on editorial_v3.publication_queue,editorial_v3.publication_receipts from public,anon,authenticated;
create trigger immutable_receipt before update or delete on editorial_v3.publication_receipts for each row execute function editorial_v3.reject_approval_mutation();