"""Discover official releases independently across the four regional desks."""
import os
import re
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

import psycopg

from .analyst import REGIONS
from .scout import MAX_FEED_BYTES, SourceItem, ingest_rss
from .source_evidence import FEEDS, fetch_public_source
from .storage import ingest_candidate


class ReleaseLinks(HTMLParser):
    def __init__(self, pattern):
        super().__init__(convert_charrefs=True)
        self.pattern = pattern
        self.links = {}
        self.href = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts = []

    def handle_data(self, data):
        if self.href:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag != "a" or not self.href:
            return
        title = " ".join(" ".join(self.parts).split())
        path = urlsplit(self.href).path
        if self.pattern.match(path):
            if len(title) < 20:
                title = path.rstrip("/").rsplit("/", 1)[-1].replace("-", " ")
            if len(title) >= 12:
                self.links[self.href] = title
        self.href = None


def listed_date(url):
    path = urlsplit(url).path
    match = re.fullmatch(r"/eurostat/web/products-euro-indicators/w/\d+-(\d{8})-[a-z]+/?", path)
    if not match:
        if urlsplit(url).hostname in {"mediaoffice.ae", "www.mediaoffice.ae"}:
            dubai = re.fullmatch(r"/en/news/(\d{4})/([a-z]+)/([0-9]{2})-([0-9]{2})/[^/]+/?", path)
            if dubai:
                year, month, day, numeric_month = dubai.groups()
                try:
                    date = datetime.strptime(f"{year}-{numeric_month}-{day}", "%Y-%m-%d")
                    if date.strftime("%B").lower() == month:
                        return date.replace(tzinfo=ZoneInfo("Asia/Dubai")).isoformat()
                except ValueError:
                    pass
        return None
    return datetime.strptime(match.group(1), "%d%m%Y").replace(
        tzinfo=ZoneInfo("Europe/Luxembourg")).isoformat()


def discover(conn):
    coverage = Counter()
    for feed in FEEDS:
        publisher, url, region, theme, hosts, pattern = feed
        try:
            raw, _, _ = fetch_public_source(url, hosts, MAX_FEED_BYTES)
            if pattern:
                parser = ReleaseLinks(re.compile(pattern))
                parser.feed(raw.decode("utf-8", errors="replace"))
                now = datetime.now(timezone.utc).isoformat()
                items = [SourceItem(link, publisher, title[:500], urljoin(url, link), now,
                                    listed_date(urljoin(url, link)))
                         for link, title in parser.links.items()
                         if urlsplit(urljoin(url, link)).hostname in hosts]
            else:
                items = ingest_rss(raw, publisher, hosts)
        except (OSError, ValueError, SyntaxError) as exc:
            print(f"::warning::{publisher} feed failed: {type(exc).__name__} {getattr(exc, 'code', '')}", flush=True)
            continue
        accepted = 0
        for item in items[:8]:
            try:
                with conn.transaction():
                    conn.execute("set local role navvyasignal_v3_ingest")
                    ingest_candidate(conn, [item], region, {theme})
                accepted += 1
            except (ValueError, psycopg.Error) as exc:
                print(f"::warning::{publisher} candidate skipped: {type(exc).__name__} {getattr(exc, 'sqlstate', '')}", flush=True)
        coverage[region] += accepted
        print(f"{publisher}: {accepted} candidates committed", flush=True)
    for region in REGIONS:
        print(f"Discovery {region}: {coverage[region]} candidates", flush=True)
    return coverage


def main():
    with psycopg.connect(os.environ["DATABASE_URL"], sslmode="require", connect_timeout=15) as conn:
        coverage = discover(conn)
    missing = set(REGIONS).difference(region for region, count in coverage.items() if count)
    if missing:
        raise SystemExit("Discovery unavailable for desks: " + ", ".join(sorted(missing)))


if __name__ == "__main__":
    main()
