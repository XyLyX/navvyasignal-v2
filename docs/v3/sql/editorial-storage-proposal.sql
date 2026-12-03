-- Proposed isolated editorial schema. Not applied to production.
-- Runtime grants deliberately excluded until restricted-role acceptance.
begin;
create schema editorial_v3;
revoke all on schema editorial_v3 from public, anon, authenticated;
create table editorial_v3.stories (
 id uuid primary key default gen_random_uuid(),
 event_fingerprint text not null unique check (event_fingerprint ~ '^[0-9a-f]{64}$'),
 headline text not null check (length(trim(headline)) > 0),
 region text not null check (region in ('north_america','europe','india_subcontinent','uae_middle_east')),
 themes text[] not null default '{}',
 created_at timestamptz not null default now()
);
create table editorial_v3.sources (
 id uuid primary key default gen_random_uuid(),
 story_id uuid not null references editorial_v3.stories(id),
 canonical_url text not null check (canonical_url ~ '^https?://'),
 source_group text not null,
 source_published_at timestamptz,
 discovered_at timestamptz not null default now(),
 unique(story_id,canonical_url)
);
create table editorial_v3.revisions (
 id uuid primary key default gen_random_uuid(),
 story_id uuid not null references editorial_v3.stories(id),
 version integer not null check(version > 0),
 body text not null,
 content_hash text not null check(content_hash ~ '^[0-9a-f]{64}$'),
 created_at timestamptz not null default now(),
 unique(story_id,version), unique(story_id,content_hash)
);
create table editorial_v3.assessments (
 id uuid primary key default gen_random_uuid(),
 revision_id uuid not null references editorial_v3.revisions(id),
 decision text not null check(decision in ('manual_review','rejected','auto_eligible')),
 evidence jsonb not null check(jsonb_typeof(evidence) = 'object'),
 policy_version text not null,
 actor text not null,
 created_at timestamptz not null default now()
);
create table editorial_v3.exclusions (
 event_fingerprint text primary key check(event_fingerprint ~ '^[0-9a-f]{64}$'),
 reason text not null,
 created_at timestamptz not null default now()
);
alter table editorial_v3.stories enable row level security;
alter table editorial_v3.sources enable row level security;
alter table editorial_v3.revisions enable row level security;
alter table editorial_v3.assessments enable row level security;
alter table editorial_v3.exclusions enable row level security;
revoke all on all tables in schema editorial_v3 from public, anon, authenticated;
-- No publication authority is created by this schema. Assessments are not approvals.
commit;
