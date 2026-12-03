create function editorial_v3.finish_publication(p_job uuid,p_owner uuid,p_attempt integer,p_destination text,p_hash text) returns void language plpgsql security invoker set search_path=pg_catalog as $$
begin
 update editorial_v3.publication_queue q set status='delivered',lease_owner=null,lease_until=null
 from editorial_v3.approvals a,editorial_v3.revisions r,editorial_v3.stories s
 where q.id=p_job and q.status='leased' and q.lease_owner=p_owner and q.attempts=p_attempt and q.lease_until>now() and a.revision_id=q.revision_id and a.content_hash=p_hash and r.id=a.revision_id and s.id=r.story_id
 and not exists(select 1 from editorial_v3.exclusions e where e.event_fingerprint=s.event_fingerprint)
 and not exists(select 1 from editorial_v3.revisions v where v.story_id=r.story_id and v.version>r.version)
 and not exists(select 1 from editorial_v3.assessments x join editorial_v3.assessments y on y.id=a.assessment_id where x.revision_id=r.id and x.created_at>y.created_at);
 if not found then raise exception 'Invalid or stale publication completion'; end if;
 insert into editorial_v3.publication_receipts(queue_id,destination,content_hash) values(p_job,p_destination,p_hash);
end $$;
create function editorial_v3.fail_publication(p_job uuid,p_owner uuid,p_attempt integer) returns void language plpgsql security invoker set search_path=pg_catalog as $$
begin
 update editorial_v3.publication_queue set status=case when attempts>=5 then 'failed' else 'pending' end,next_attempt_at=now()+make_interval(mins=>attempts*5),lease_owner=null,lease_until=null where id=p_job and status='leased' and lease_owner=p_owner and attempts=p_attempt and lease_until>now();
 if not found then raise exception 'Invalid or stale publication failure'; end if;
end $$;
revoke all on function editorial_v3.finish_publication(uuid,uuid,integer,text,text),editorial_v3.fail_publication(uuid,uuid,integer) from public,anon,authenticated;