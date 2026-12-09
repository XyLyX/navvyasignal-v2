"""Private legacy search bridge. Search results are leads, never approvals."""
import os
from datetime import datetime, timezone
from urllib.parse import urlsplit
import psycopg
from .legacy_discovery import discover, SOURCES
from .scout import SourceItem
from .storage import ingest_candidate
from .analyst import THEMES
from .source_evidence import checked_url, HOSTS

class SearchEditor:
    GROUPS = {key: (key.replace("_", " "),) for key in SOURCES}
    GROUPS["europe"] = ("Europe and the World",)
    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    def log(self, message):
        print(message, flush=True)

def recover(conn):
    editor = SearchEditor()
    for region in ("uae_middle_east", "india_subcontinent", "north_america", "europe"):
        domains = SOURCES[region]
        audit = discover(editor, region)
        observed = {url for p in audit["passes"] for url in p.get("result_urls", [])}
        accepted = 0
        for candidate in audit["candidates"]:
            theme = str(candidate.get("theme", "")).lower().replace(" ", "_").replace("-", "_")
            theme = theme if theme in THEMES else "business"
            for source in candidate["sources"]:
                url = source["url"]
                if url not in observed or (urlsplit(url).hostname or "").removeprefix("www.") not in domains:
                    continue
                try:
                    checked_url(url, HOSTS)
                    item = SourceItem(url, source["publisher"], candidate["title"], url,
                                      datetime.now(timezone.utc).isoformat(), source["published_at"])
                    with conn.transaction():
                        conn.execute("set local role navvyasignal_v3_ingest")
                        ingest_candidate(conn, [item], region, {theme})
                    accepted += 1
                except (ValueError, psycopg.Error) as exc:
                    print("Regional lead skipped:", type(exc).__name__, flush=True)

        print(f"Regional search {region}: {accepted} accepted leads; {len(audit['passes'])} passes", flush=True)

if __name__ == "__main__":
    with psycopg.connect(os.environ["DATABASE_URL"], sslmode="require", connect_timeout=15) as conn:
        recover(conn)
