"""Reconcile approved revisions with verified website and RSS deliveries."""
import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4
from xml.etree import ElementTree as ET

import psycopg

from .export_approved import QUERY, build_snapshot

BASE = "https://navvyasignal.com"
SNAPSHOT_PATH = "/v3-approved/snapshot.json"
LIMIT = 8 * 1024 * 1024

APPROVE = """
insert into editorial_v3.approvals(revision_id,assessment_id,content_hash,approved_by)
select r.id,v.id,r.content_hash,'v3-routine-statistics'
from editorial_v3.assessments v
join editorial_v3.revisions r on r.id=v.revision_id
join editorial_v3.stories s on s.id=r.story_id
where v.decision='auto_eligible' and v.policy_version in ('routine-statistics-v1','routine-statistics-v2','routine-statistics-v3')
  and v.evidence->>'all_supported'='true' and v.evidence->>'headline_verdict'='supported'
  and not exists(select 1 from editorial_v3.approvals a where a.revision_id=r.id)
  and not exists(select 1 from editorial_v3.assessments n where n.revision_id=r.id and n.id<>v.id and (n.created_at,n.id)>=(v.created_at,v.id))
  and not exists(select 1 from editorial_v3.revisions n where n.story_id=r.story_id and n.version>r.version)
  and not exists(select 1 from editorial_v3.exclusions x where x.event_fingerprint=s.event_fingerprint)
  and not editorial_v3.is_held(s.headline,r.body)
  and s.format='signal' and editorial_v3.routine_source(s.id)
on conflict(revision_id) do nothing
"""


class PublicRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, target):
        parts = urlsplit(target)
        if (parts.scheme, parts.netloc) != ("https", "navvyasignal.com"):
            raise ValueError("Unexpected public redirect")
        return super().redirect_request(req, fp, code, msg, headers, target)


def read_public(path):
    request = Request(BASE + path, headers={"Cache-Control": "no-cache", "User-Agent": "NavvyaSignal delivery verifier"})
    with build_opener(PublicRedirect()).open(request, timeout=15) as response:
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("Public response exceeds verification size limit")
    return data


def connect():
    return psycopg.connect(os.environ["V3_DELIVERY_DATABASE_URL"], sslmode="require", connect_timeout=15)


def stage(target):
    with connect() as conn, conn.transaction():
        conn.execute("set local role navvyasignal_v3_delivery")
        if os.environ.get("V3_AUTO_APPROVAL") == "1":
            saved = conn.execute(APPROVE).rowcount
            print(f"Routine auto-approvals: {saved}", flush=True)
        rows = conn.execute(QUERY).fetchall()
        payload, digest = build_snapshot(rows)
        conn.execute("""select sum(editorial_v3.enqueue_approved(a.revision_id))
          from editorial_v3.approvals a where not exists(
            select 1 from editorial_v3.publication_queue q where q.revision_id=a.revision_id)""").fetchone()
        if os.environ.get("V3_RUNTIME_WRITE") == "1":
            conn.execute("""insert into public.navvyasignal_runtime_snapshot(id,payload,digest)
              values (1,%s,%s) on conflict(id) do update
              set payload=excluded.payload,digest=excluded.digest,updated_at=now()
              where navvyasignal_runtime_snapshot.digest is distinct from excluded.digest""", (payload,digest))
        # A runner lost on its final attempt must not leave an immortal lease.
        conn.execute("""update editorial_v3.publication_queue
          set status='failed',lease_owner=null,lease_until=null
          where status='leased' and attempts>=5 and lease_until<now()""")
    target.write_bytes(payload.encode("utf-8"))
    target.with_suffix(".sha256").write_text(digest + "\n", encoding="utf-8")
    print(f"Curated revisions: {len(rows)}, snapshot SHA-256: {digest}")


def snapshot_is_live(target):
    try:
        return read_public(SNAPSHOT_PATH) == target.read_bytes()
    except HTTPError as exc:
        if exc.code == 404:
            return False
        raise


def parsed_links(raw, tag):
    root = ET.fromstring(raw)
    return {node.text for node in root.iter() if node.tag.rsplit("}", 1)[-1] == tag}


def reconcile(target):
    raw = target.read_bytes()
    if not snapshot_is_live(target):
        raise RuntimeError("Approved snapshot does not match the public site")
    entries = {e["revision_id"]: e for e in json.loads(raw)["entries"]}
    sitemap = parsed_links(read_public("/sitemap.xml"), "loc")
    rss_links = parsed_links(read_public("/rss.xml"), "guid")
    owner = uuid4()
    failures = 0
    with connect() as conn:
        for channel in ("website", "rss"):
            for _ in range(100):
                with conn.transaction():
                    conn.execute("set local role navvyasignal_v3_delivery")
                    job = conn.execute("""select id,revision_id,attempts
                       from editorial_v3.claim_publication(%s,%s)""", (owner, channel)).fetchone()
                if not job:
                    break
                job_id, revision_id, attempt = job
                entry = entries.get(str(revision_id))
                try:
                    if not entry:
                        raise ValueError("Revision absent from approved snapshot")
                    path = "/signals/" + entry["slug"]
                    article = BASE + path
                    if channel == "website":
                        page = read_public(path)
                        if article not in sitemap or len(page) <= 500 or (
                                ('rel="canonical" href="' + article + '"').encode() not in page
                                and ('href="' + article + '" rel="canonical"').encode() not in page):
                            raise ValueError("Article canonical or sitemap entry missing")
                        destination = article
                    else:
                        if article not in rss_links:
                            raise ValueError("Story missing from RSS")
                        destination = BASE + "/rss.xml"
                    with conn.transaction():
                        conn.execute("set local role navvyasignal_v3_delivery")
                        conn.execute("select editorial_v3.finish_publication(%s,%s,%s,%s,%s)",
                                     (job_id, owner, attempt, destination, entry["content_hash"]))
                    print(f"Verified {channel} delivery: {revision_id}", flush=True)
                except (OSError, ValueError) as exc:
                    failures += 1
                    with conn.transaction():
                        conn.execute("set local role navvyasignal_v3_delivery")
                        conn.execute("select editorial_v3.fail_publication(%s,%s,%s)", (job_id, owner, attempt))
                    print(f"::warning::Delivery verification failed for {channel} {revision_id}: {type(exc).__name__}")
    print("Verified public snapshot SHA-256:", hashlib.sha256(raw).hexdigest())
    if failures:
        raise RuntimeError(f"{failures} channel deliveries scheduled for retry")


def main():
    operation, name = sys.argv[1:]
    target = Path(name)
    if operation == "stage":
        stage(target)
    elif operation == "reconcile":
        reconcile(target)
    elif operation == "is-live":
        sys.exit(0 if snapshot_is_live(target) else 3)
    else:
        raise ValueError("Unknown delivery operation")


if __name__ == "__main__":
    main()
