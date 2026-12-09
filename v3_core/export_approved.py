"""Export approved current revisions only; never publish or mutate database state."""
import os
import sys
from pathlib import Path
from .publication_snapshot import build_snapshot

QUERY = """
select r.id,s.id,case when a.approved_by='v3-routine-statistics' then r.body::jsonb->>'headline' else s.headline end,s.region,s.themes,r.body,r.content_hash,a.approved_at
from editorial_v3.approvals a
join editorial_v3.revisions r on r.id=a.revision_id
join editorial_v3.stories s on s.id=r.story_id
join editorial_v3.assessments v on v.id=a.assessment_id and v.revision_id=r.id
where a.content_hash=r.content_hash
and v.evidence->>'all_supported'='true'
and (v.decision='manual_review' or (v.decision='auto_eligible' and a.approved_by='v3-routine-statistics' and v.policy_version in ('routine-statistics-v1','routine-statistics-v2','routine-statistics-v3')))
and not editorial_v3.is_held(s.headline,r.body)
and not exists(select 1 from editorial_v3.exclusions x where x.event_fingerprint=s.event_fingerprint)
and not exists(select 1 from editorial_v3.revisions n where n.story_id=s.id and n.version>r.version)
and not exists(select 1 from editorial_v3.assessments n where n.revision_id=r.id and n.id<>v.id and (n.created_at,n.id)>=(v.created_at,v.id))
order by a.approved_at desc,s.id
"""

def main():
    import psycopg
    with psycopg.connect(os.environ["V3_EXPORT_DATABASE_URL"]) as conn:
        with conn.transaction():
            conn.execute("set transaction read only")
            conn.execute("set local role navvyasignal_v3_export")
            rows=conn.execute(QUERY).fetchall()
    payload,digest=build_snapshot(rows)
    target=Path(sys.argv[1])
    target.write_bytes(payload.encode("utf-8") if isinstance(payload,str) else payload)
    target.with_suffix(".sha256").write_text(digest+"\n",encoding="utf-8")
    print(f"Approved snapshot exported: {len(rows)} entries")

if __name__=="__main__":
    main()
