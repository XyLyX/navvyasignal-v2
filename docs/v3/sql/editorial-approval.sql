create table editorial_v3.approvals (
 revision_id uuid primary key references editorial_v3.revisions(id),
 assessment_id uuid not null references editorial_v3.assessments(id),
 content_hash text not null check(content_hash ~ '^[0-9a-f]{64}$'),
 approved_by text not null,
 approved_at timestamptz not null default now()
);
alter table editorial_v3.approvals enable row level security;
revoke all on editorial_v3.approvals from public,anon,authenticated;
create function editorial_v3.guard_approval() returns trigger language plpgsql security invoker set search_path=pg_catalog as $$
begin
 if not exists(select 1 from editorial_v3.revisions r join editorial_v3.assessments a on a.revision_id=r.id join editorial_v3.stories s on s.id=r.story_id where r.id=new.revision_id and a.id=new.assessment_id and r.content_hash=new.content_hash and a.decision='manual_review' and a.evidence->>'all_supported'='true' and not exists(select 1 from editorial_v3.exclusions e where e.event_fingerprint=s.event_fingerprint) and not exists(select 1 from editorial_v3.revisions newer where newer.story_id=r.story_id and newer.version>r.version) and not exists(select 1 from editorial_v3.assessments later where later.revision_id=r.id and later.created_at>a.created_at)) then raise exception 'Approval evidence invalid'; end if;
 return new;
end $$;
create trigger guard_approval before insert on editorial_v3.approvals for each row execute function editorial_v3.guard_approval();
create function editorial_v3.reject_approval_mutation() returns trigger language plpgsql security invoker set search_path=pg_catalog as $$ begin raise exception 'Approval is immutable'; end $$;
create trigger immutable_approval before update or delete on editorial_v3.approvals for each row execute function editorial_v3.reject_approval_mutation();