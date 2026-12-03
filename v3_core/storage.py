"""Private ingestion adapter. Caller supplies a restricted psycopg connection.
No approval, assessment, publication, or network authority is provided here.
"""
from hashlib import sha256
from datetime import datetime
from email.utils import parsedate_to_datetime
from .analyst import assemble, source_group
from .policy import fingerprint, canonical_url
from .editor import prepare_candidate

def timestamp(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        dt = parsedate_to_datetime(value)
    if dt.tzinfo is None:
        raise ValueError("Source timestamp must include timezone")
    return dt

def ingest_candidate(conn, items, region, themes, body=None):
    """Atomically store a candidate; never infer verification from ingestion.
    Caller must supply independently clustered items. Draft body is optional.
    """
    bundle = assemble(items, region, frozenset(themes))
    candidate = prepare_candidate(bundle)
    key = fingerprint(bundle.headline, bundle.source_urls)
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("select current_user")
            if cur.fetchone()[0] != "navvyasignal_v3_ingest":
                raise PermissionError("Restricted ingestion role required")
            cur.execute("select 1 from editorial_v3.exclusions where event_fingerprint=%s", (key,))
            if cur.fetchone():
                raise ValueError("Excluded candidate")
            cur.execute("""insert into editorial_v3.stories(event_fingerprint,headline,region,themes)
                values (%s,%s,%s,%s) on conflict(event_fingerprint) do nothing""",
                (key,bundle.headline,region,sorted(bundle.themes)))
            cur.execute("select id,region,themes from editorial_v3.stories where event_fingerprint=%s",(key,))
            story_id, stored_region, stored_themes = cur.fetchone()
            if stored_region != region or set(stored_themes) != set(bundle.themes):
                raise ValueError("Existing candidate routing differs")
            for item in items:
                url = canonical_url(item.url)
                cur.execute("""insert into editorial_v3.sources(story_id,canonical_url,source_group,source_published_at,discovered_at)
                    values (%s,%s,%s,%s,%s) on conflict(story_id,canonical_url) do nothing""",
                    (story_id,url,source_group(url),timestamp(item.published_at),timestamp(item.discovered_at)))
            if body is not None:
                if not body.strip():
                    raise ValueError("Empty draft")
                digest = sha256(body.encode("utf-8")).hexdigest()
                cur.execute("""insert into editorial_v3.revisions(story_id,version,body,content_hash)
                    select %s,coalesce(max(version),0)+1,%s,%s from editorial_v3.revisions where story_id=%s
                    on conflict(story_id,content_hash) do nothing""",(story_id,body,digest,story_id))
    return story_id,candidate
