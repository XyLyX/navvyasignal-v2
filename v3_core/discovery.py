"""Shadow discovery only: no drafting, verification or publication."""
import os
import urllib.request
from urllib.parse import urlsplit
import psycopg
from .scout import ingest_rss, MAX_FEED_BYTES
from .storage import ingest_candidate

FEEDS = (
    ("SEBI", "https://www.sebi.gov.in/sebirss.xml", "india_subcontinent", "markets_capital", frozenset({"www.sebi.gov.in","sebi.gov.in"})),
    ("European Central Bank", "https://www.ecb.europa.eu/rss/press.html", "europe", "markets_capital", frozenset({"www.ecb.europa.eu","ecb.europa.eu"})),
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml", "north_america", "markets_capital", frozenset({"www.federalreserve.gov","federalreserve.gov"})),
)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def main():
    opener = urllib.request.build_opener(NoRedirect())
    total = 0
    failures = 0
    with psycopg.connect(os.environ["DATABASE_URL"], sslmode="require", connect_timeout=15) as conn:
        for publisher, url, region, theme, hosts in FEEDS:
            try:
                request = urllib.request.Request(url, headers={"User-Agent":"NavvyaSignal shadow discovery/3.0"})
                with opener.open(request, timeout=20) as response:
                    if urlsplit(response.geturl()).hostname not in hosts:
                        raise ValueError("Unexpected feed host")
                    items = ingest_rss(response.read(MAX_FEED_BYTES+1), publisher, hosts)
                if not items:
                    raise ValueError("Feed contains no eligible entries")
                accepted=0
                for item in items[:5]:
                    try:
                        with conn.transaction():
                            conn.execute("set local role navvyasignal_v3_ingest")
                            _, candidate = ingest_candidate(conn, [item], region, {theme})
                            assert candidate.status == "manual_review"
                        accepted += 1
                    except Exception as exc:
                        print("::warning::Candidate rejected",publisher,type(exc).__name__,flush=True)
                total += accepted
                if not accepted:
                    raise ValueError("No eligible candidates persisted")
                print(publisher, "candidates processed:", accepted)

            except Exception as exc:
                print(publisher, 'source failed:', type(exc).__name__, getattr(exc, 'code', None), getattr(exc, 'sqlstate', None), flush=True)
                failures += 1
                continue
    if not total:
        raise RuntimeError("No candidates discovered")
    print("Shadow candidates processed:", total)
    if failures:
        print("::warning::Partial discovery: source failures require attention", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Discovery failed:", type(exc).__name__, getattr(exc,"sqlstate",None))
        raise SystemExit(1) from None
