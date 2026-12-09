"""Fetch official HTTPS sources; redirects remain restricted to publisher hosts."""
from html.parser import HTMLParser
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlsplit, quote, urlunsplit
from urllib.error import HTTPError, URLError
from time import sleep
from .draft_contract import Evidence
from .policy import canonical_url

from subprocess import run
from urllib.parse import urljoin

FEEDS = (
    ("European Central Bank", "https://www.ecb.europa.eu/rss/press.html", "europe", "markets_capital",
     frozenset({"www.ecb.europa.eu", "ecb.europa.eu"}), None),
    ("Eurostat", "https://ec.europa.eu/eurostat/web/euro-indicators", "europe", "markets_capital",
     frozenset({"ec.europa.eu"}), r"^/eurostat/web/products-euro-indicators/w/\d+-\d{8}-[a-z]+/?$"),
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml", "north_america", "markets_capital",
     frozenset({"www.federalreserve.gov", "federalreserve.gov"}), None),
    ("U.S. Bureau of Economic Analysis", "https://apps.bea.gov/rss/rss.xml", "north_america", "markets_capital",
     frozenset({"apps.bea.gov", "www.bea.gov", "bea.gov"}), None),
    ("U.S. Bureau of Labor Statistics", "https://www.bls.gov/feed/bls_latest.rss", "north_america", "markets_capital",
     frozenset({"www.bls.gov", "bls.gov"}), None),
    ("Press Information Bureau", "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=1", "india_subcontinent", "business",
     frozenset({"pib.gov.in", "www.pib.gov.in", "pib.nic.in", "www.pib.nic.in"}), None),
    ("SEBI", "https://www.sebi.gov.in/sebirss.xml", "india_subcontinent", "markets_capital",
     frozenset({"www.sebi.gov.in", "sebi.gov.in"}), None),
    ("Central Bank of the UAE RSS", "https://centralbank.ae/en/rss-feed/news-and-insights/", "uae_middle_east", "markets_capital",
     frozenset({"centralbank.ae", "www.centralbank.ae"}), None),
    ("Central Bank of the UAE", "https://centralbank.ae/en/news-and-publications/news-and-insights/", "uae_middle_east", "markets_capital",
     frozenset({"centralbank.ae", "www.centralbank.ae"}), r"^/en/news-and-publications/news-and-insights/press-release/[^/]+/?$"),
    ("Dubai Media Office", "https://www.mediaoffice.ae/en/", "uae_middle_east", "business",
     frozenset({"mediaoffice.ae", "www.mediaoffice.ae"}), r"^/en/news/\d{4}/[^/]+/\d{2}-\d{2}/[^/]+/?$"),
    ("BBC India", "https://feeds.bbci.co.uk/news/world/asia/india/rss.xml", "india_subcontinent", "business",
     frozenset({"feeds.bbci.co.uk", "www.bbc.com", "www.bbc.co.uk", "bbc.com", "bbc.co.uk"}), None),
    ("BBC Middle East", "https://feeds.bbci.co.uk/news/world/middle_east/rss.xml", "uae_middle_east", "business",
     frozenset({"feeds.bbci.co.uk", "www.bbc.com", "www.bbc.co.uk", "bbc.com", "bbc.co.uk"}), None),
)
from .legacy_discovery import SOURCES
SEARCH_HOSTS = frozenset(host for domains in SOURCES.values() for domain in domains for host in (domain, "www." + domain))
HOSTS = frozenset(host for feed in FEEDS for host in feed[4]) | SEARCH_HOSTS
MAX_BYTES = 3_000_000


def checked_url(url, hosts):
    url = canonical_url(url)
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in hosts or parsed.port not in (None, 443):
        raise ValueError("Unapproved source")
    return url


class SourceRedirect(HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = hosts

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        checked_url(newurl, self.hosts)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_public_source(url, hosts, limit):
    checked_url(url, hosts)
    parsed = urlsplit(url)
    if parsed.hostname in {'www.sebi.gov.in', 'sebi.gov.in'}:
        for prefix in ('/https:/www.sebi.gov.in/', '/https:/sebi.gov.in/', '/https://www.sebi.gov.in/', '/https://sebi.gov.in/'):
            if parsed.path.startswith(prefix):
                parsed = parsed._replace(path='/' + parsed.path[len(prefix):])
                break
    url = urlunsplit(parsed._replace(path=quote(parsed.path, safe="/%:@")))
    checked_url(url, hosts)
    # Canonical identity removes trailing slashes, but some official servers
    # require them for retrieval. Keep identity stable and retry only on the
    # same validated publisher host.
    parsed = urlsplit(url)
    alternate = urlunsplit(parsed._replace(path=parsed.path.rstrip("/") + "/"))
    retry_slash = False
    for attempt in range(3):
        target = alternate if attempt == 1 and retry_slash else url
        checked_url(target, hosts)
        request = Request(target, headers={"User-Agent": "NavvyaSignal source reader/3.0"})
        try:
            with build_opener(SourceRedirect(hosts)).open(request, timeout=12) as response:
                raw = response.read(limit + 1)
                if len(raw) > limit:
                    raise ValueError("Source exceeds size limit")
                return raw, response.headers.get_content_type(), response.headers.get_content_charset()
        except HTTPError as exc:
            if attempt == 0 and exc.code == 404 and alternate != url:
                retry_slash = True
                continue
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        retry_slash = False
        sleep(1 + attempt)



class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = False
        self.excluded = []
        self.parts = []
        self.documents = []

    def handle_starttag(self, tag, attrs):
        if tag in ("nav", "footer", "aside", "script", "style", "header"):
            self.excluded.append(tag)
        if self.excluded:
            return
        if tag in ("p", "h1", "h2", "li"):
            self.active = True
        if tag == "a":
            href = dict(attrs).get("href") or ""
            if urlsplit(href).path.lower().endswith(".pdf"):
                self.documents.append(href)

    def handle_endtag(self, tag):
        if self.excluded:
            if tag == self.excluded[-1]:
                self.excluded.pop()
            return
        if tag in ("p", "h1", "h2", "li"):
            self.active = False
            self.parts.append("\n")

    def handle_data(self, data):
        if self.active and not self.excluded:
            self.parts.append(data)


def pdf_text(raw):
    process = run(["pdftotext", "-f", "1", "-l", "12", "-", "-"], input=raw,
                  capture_output=True, timeout=12, check=True)
    return process.stdout.decode("utf-8", errors="replace")


def fetch_evidence(url):
    url = checked_url(url, HOSTS)
    host = urlsplit(url).hostname
    domain = host.removeprefix("www.")
    publisher_hosts = next((feed[4] for feed in FEEDS if host in feed[4]), frozenset({domain, "www." + domain}))
    parsed = urlsplit(url)
    if parsed.path.rstrip("/") in ("", "/news", "/en", "/en/news", "/media", "/latest", "/world", "/news/world"):
        raise ValueError("Listing or homepage is not article evidence")
    raw, kind, charset = fetch_public_source(url, publisher_hosts, MAX_BYTES)
    if raw.startswith(b"%PDF-"):
        text = pdf_text(raw)
    elif kind in ("text/html", "application/xhtml+xml"):
        parser = Paragraphs()
        parser.feed(raw.decode(charset or "utf-8", errors="replace"))
        text = " ".join(parser.parts)
        if urlsplit(url).hostname in {"centralbank.ae", "www.centralbank.ae"}:
            documents = [urljoin(url, link) for link in parser.documents
                         if urlsplit(urljoin(url, link)).path.startswith("/media/")
                         and urlsplit(urljoin(url, link)).hostname in publisher_hosts]
            if documents:
                document, content_type, _ = fetch_public_source(documents[0], publisher_hosts, MAX_BYTES)
                if content_type == "application/pdf" and document.startswith(b"%PDF-"):
                    text = pdf_text(document) + "\n" + text
    else:
        raise ValueError("Unsupported evidence type")
    excerpt = " ".join(text.split())[:24000]
    if len(excerpt) < 180:
        raise ValueError("Insufficient source text")
    return Evidence(url, excerpt)
