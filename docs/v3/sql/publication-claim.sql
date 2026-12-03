create function editorial_v3.enqueue_approved(p_revision uuid) returns integer language plpgsql security invoker set search_path=pg_catalog as $$
declare n integer;
begin
 insert into editorial_v3.publication_queue(revision_id,channel,idempotency_key)
 select a.revision_id,c.channel,a.revision_id::text||':'||c.channel
 from editorial_v3.approvals a join editorial_v3.revisions r on r.id=a.revision_id join editorial_v3.stories s on s.id=r.story_id
 cross join (values ('website'),('rss'),('linkedin_draft')) c(channel)
 where a.revision_id=p_revision and not exists(select 1 from editorial_v3.exclusions e where e.event_fingerprint=s.event_fingerprint)
 and not exists(select 1 from editorial_v3.revisions v where v.story_id=r.story_id and v.version>r.version)
 and not exists(select 1 from editorial_v3.assessments x join editorial_v3.assessments y on y.id=a.assessment_id where x.revision_id=r.id and x.created_at>y.created_at)
 on conflict(revision_id,channel) do nothing;
 get diagnostics n=row_count; return n;
end $$;
revoke all on function editorial_v3.enqueue_approved(uuid) from public,anon,authenticated;
create function editorial_v3.claim_publication(p_owner uuid,p_channel text) returns setof editorial_v3.publication_queue language sql security invoker set search_path=pg_catalog as $$
 update editorial_v3.publication_queue q set status='leased',lease_owner=p_owner,lease_until=now()+interval '5 minutes',attempts=q.attempts+1
 where q.id=(select z.id from editorial_v3.publication_queue z join editorial_v3.approvals a on a.revision_id=z.revision_id join editorial_v3.revisions r on r.id=a.revision_id join editorial_v3.stories s on s.id=r.story_id where z.channel=p_channel and z.attempts<5 and z.next_attempt_at<=now() and (z.status='pending' or (z.status='leased' and z.lease_until<now())) and not exists(select 1 from editorial_v3.exclusions e where e.event_fingerprint=s.event_fingerprint) and not exists(select 1 from editorial_v3.revisions v where v.story_id=r.story_id and v.version>r.version) and not exists(select 1 from editorial_v3.assessments x join editorial_v3.assessments y on y.id=a.assessment_id where x.revision_id=r.id and x.created_at>y.created_at) order by z.created_at for update of z skip locked limit 1) returning q.*;
$$;
revoke all on function editorial_v3.claim_publication(uuid,text) from public,anon,authenticated;