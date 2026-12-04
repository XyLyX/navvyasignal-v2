-- Private production editorial bridge. Website and RSS are the only enabled channels.
alter table editorial_v3.stories add column format text not null default 'signal'
  check (format in ('signal','insight','long_read'));
create index v3_sources_canonical_url on editorial_v3.sources(canonical_url);
create index v3_assessments_revision_time on editorial_v3.assessments(revision_id,created_at desc);

create function editorial_v3.is_held(p_headline text, p_body text)
returns boolean language sql immutable security invoker set search_path=pg_catalog as $$
  select concat_ws(' ',p_headline,p_body) ~* '(ns[-_ ]rei[-_ ]001|strategic outlook)'
$$;
revoke all on function editorial_v3.is_held(text,text) from public,anon,authenticated;
grant execute on function editorial_v3.is_held(text,text)
  to navvyasignal_v3_verifier,navvyasignal_v3_export,navvyasignal_v3_ingest;

alter policy verifier_assessment_insert on editorial_v3.assessments with check (
  actor=current_user and (decision in ('manual_review','rejected') or
  (decision='auto_eligible' and policy_version='routine-statistics-v1'
   and evidence->>'all_supported'='true' and evidence->>'headline_verdict'='supported'
   and evidence#>>'{eligibility,rule}'='routine-statistics-v1'))
);

create role navvyasignal_v3_delivery nologin noinherit nobypassrls;
grant navvyasignal_v3_delivery to navvyasignal_v3_verify_runtime with inherit false,set true;
grant usage on schema editorial_v3 to navvyasignal_v3_delivery;
grant select on editorial_v3.stories,editorial_v3.sources,editorial_v3.revisions,
  editorial_v3.assessments,editorial_v3.approvals,editorial_v3.exclusions to navvyasignal_v3_delivery;
grant insert on editorial_v3.approvals to navvyasignal_v3_delivery;
grant select,insert,update on editorial_v3.publication_queue to navvyasignal_v3_delivery;
grant select,insert on editorial_v3.publication_receipts to navvyasignal_v3_delivery;
grant execute on function editorial_v3.is_held(text,text),
  editorial_v3.enqueue_approved(uuid),editorial_v3.claim_publication(uuid,text),
  editorial_v3.finish_publication(uuid,uuid,integer,text,text),
  editorial_v3.fail_publication(uuid,uuid,integer) to navvyasignal_v3_delivery;

create policy delivery_story_read on editorial_v3.stories for select to navvyasignal_v3_delivery using (true);
create policy delivery_source_read on editorial_v3.sources for select to navvyasignal_v3_delivery using (true);
create policy delivery_revision_read on editorial_v3.revisions for select to navvyasignal_v3_delivery using (true);
create policy delivery_assessment_read on editorial_v3.assessments for select to navvyasignal_v3_delivery using (true);
create policy delivery_approval_read on editorial_v3.approvals for select to navvyasignal_v3_delivery using (true);
create policy delivery_exclusion_read on editorial_v3.exclusions for select to navvyasignal_v3_delivery using (true);
create policy delivery_approval_insert on editorial_v3.approvals for insert to navvyasignal_v3_delivery
  with check (approved_by='v3-routine-statistics');
create policy delivery_queue_read on editorial_v3.publication_queue for select to navvyasignal_v3_delivery
  using (channel in ('website','rss'));
create policy delivery_queue_insert on editorial_v3.publication_queue for insert to navvyasignal_v3_delivery
  with check (channel in ('website','rss'));
create policy delivery_queue_update on editorial_v3.publication_queue for update to navvyasignal_v3_delivery
  using (channel in ('website','rss')) with check (channel in ('website','rss'));
create policy delivery_receipt_read on editorial_v3.publication_receipts for select to navvyasignal_v3_delivery
  using (exists(select 1 from editorial_v3.publication_queue q where q.id=queue_id));
create policy delivery_receipt_insert on editorial_v3.publication_receipts for insert to navvyasignal_v3_delivery
  with check (exists(select 1 from editorial_v3.publication_queue q join editorial_v3.approvals a
    on a.revision_id=q.revision_id where q.id=queue_id and q.status='delivered' and a.content_hash=publication_receipts.content_hash
    and ((q.channel='website' and destination ~ '^https://navvyasignal\.com/signals/signal-[0-9a-f-]+$')
      or (q.channel='rss' and destination='https://navvyasignal.com/rss.xml'))));

create function editorial_v3.routine_source(p_story uuid)
returns boolean language sql stable security invoker set search_path=pg_catalog as $$
  select count(*)=1 and coalesce(bool_and(
    canonical_url ~ '^https://ec\.europa\.eu/eurostat/web/products-euro-indicators/w/[0-9]+-[0-9]{8}-[a-z]+$'
    and source_published_at between now()-interval '4 days' and now()
  ),false) from editorial_v3.sources where story_id=p_story
$$;
revoke all on function editorial_v3.routine_source(uuid) from public,anon,authenticated;
grant execute on function editorial_v3.routine_source(uuid) to navvyasignal_v3_delivery;

create or replace function editorial_v3.guard_approval()
returns trigger language plpgsql security invoker set search_path=pg_catalog as $$
begin
  if not exists(
    select 1 from editorial_v3.revisions r
    join editorial_v3.assessments a on a.revision_id=r.id
    join editorial_v3.stories s on s.id=r.story_id
    where r.id=new.revision_id and a.id=new.assessment_id
      and r.content_hash=new.content_hash and a.evidence->>'all_supported'='true'
      and not editorial_v3.is_held(s.headline,r.body)
      and not exists(select 1 from editorial_v3.exclusions e where e.event_fingerprint=s.event_fingerprint)
      and not exists(select 1 from editorial_v3.revisions n where n.story_id=r.story_id and n.version>r.version)
      and not exists(select 1 from editorial_v3.assessments n where n.revision_id=r.id and n.id<>a.id and (n.created_at,n.id)>=(a.created_at,a.id))
      and case when current_user='navvyasignal_v3_delivery' then
           a.decision='auto_eligible' and s.format='signal' and a.policy_version='routine-statistics-v1'
           and a.evidence->>'headline_verdict'='supported'
           and a.evidence#>>'{eligibility,rule}'='routine-statistics-v1'
           and editorial_v3.routine_source(s.id)
           and concat_ws(' ', s.headline, r.body::jsonb->>'headline',
              (select string_agg(claim->>'text',' ') from jsonb_array_elements(r.body::jsonb->'claims') claim))
             !~* '\m(militar\w*|wars?|conflict\w*|attacks?|casualt\w*|death\w*|terror\w*|alleg\w*|criminal\w*|fraud\w*|sanction\w*|elections?|leak\w*|disput\w*|lawsuits?|enforcement|forecast\w*|predict\w*|tariffs?|politic\w*|recommend\w*|buy|sell)\M'
        else a.decision='manual_review' and new.approved_by<>'v3-routine-statistics' end
  ) then
    raise exception 'Approval evidence invalid';
  end if;
  return new;
end
$$;

create or replace function editorial_v3.enqueue_approved(p_revision uuid)
returns integer language plpgsql security invoker set search_path=pg_catalog as $$
declare n integer;
begin
  insert into editorial_v3.publication_queue(revision_id,channel,idempotency_key)
  select r.id,c.channel,r.id::text||':'||c.channel
  from editorial_v3.approvals a
  join editorial_v3.revisions r on r.id=a.revision_id
  join editorial_v3.stories s on s.id=r.story_id
  join editorial_v3.assessments v on v.id=a.assessment_id
  cross join (values ('website'),('rss')) c(channel)
  where r.id=p_revision and not editorial_v3.is_held(s.headline,r.body)
    and not exists(select 1 from editorial_v3.exclusions e where e.event_fingerprint=s.event_fingerprint)
    and not exists(select 1 from editorial_v3.revisions n where n.story_id=s.id and n.version>r.version)
    and not exists(select 1 from editorial_v3.assessments n where n.revision_id=r.id and n.id<>v.id and (n.created_at,n.id)>=(v.created_at,v.id))
  on conflict(revision_id,channel) do nothing;
  get diagnostics n=row_count;
  return n;
end
$$;
create index v3_queue_pending on editorial_v3.publication_queue(channel,next_attempt_at,created_at)
  where status in ('pending','leased');
