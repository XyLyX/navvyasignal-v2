"""Fetch only validated official HTTPS hosts; never follow redirects."""
from html.parser import HTMLParser
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlsplit
from .draft_contract import Evidence
from .policy import canonical_url

HOSTS = frozenset({"www.ecb.europa.eu","ecb.europa.eu","www.federalreserve.gov","federalreserve.gov","www.sebi.gov.in","sebi.gov.in"})
MAX_BYTES = 2_000_000

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = False
        self.parts = []
    def handle_starttag(self,tag,attrs):
        if tag == "p":
            self.active = True
    def handle_endtag(self,tag):
        if tag == "p":
            self.active = False
            self.parts.append("\n")
    def handle_data(self,data):
        if self.active:
            self.parts.append(data)

def fetch_evidence(url):
    url = canonical_url(url)
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in HOSTS or parsed.port not in (None,443):
        raise ValueError("Unapproved source")
    with build_opener(NoRedirect()).open(Request(url,headers={"User-Agent":"NavvyaSignal shadow/3.0"}),timeout=20) as response:
        if response.headers.get_content_type() != "text/html":
            raise ValueError("Unsupported evidence type")
        raw = response.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:
            raise ValueError("Evidence exceeds limit")
        parser = Paragraphs()
        parser.feed(raw.decode(response.headers.get_content_charset() or "utf-8",errors="replace"))
    excerpt = " ".join(" ".join(parser.parts).split())[:24000]
    if len(excerpt)<100:
        raise ValueError("Insufficient evidence")
    return Evidence(url,excerpt)
