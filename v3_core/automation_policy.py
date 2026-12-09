"""Fail-closed pilot rules for official, routine, attributable statistics."""
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

RULE_VERSION = "routine-statistics-v3"
ALLOWLIST = {
    "www.sebi.gov.in": re.compile(r"^/sebi_data/commondocs/[a-z]{3}-\d{4}/Extension%20of%20timelines%20for%20compliance_p\.pdf$"),
    "www.mediaoffice.ae": re.compile(r"^/en/news/\d{4}/[a-z]+/\d{2}-\d{2}/[a-z0-9-]+-visits-gitex-global(?:-\d{4})?$"),
    "www.bea.gov": re.compile(r"^/news/\d{4}/(?:us-international-trade-goods-and-services|gross-domestic-product|personal-income-and-outlays)[a-z0-9-]*/?$"),
    "www.bls.gov": re.compile(r"^/news\.release/(?:cpi|ppi|empsit|realer|prod2|eci)\.nr0\.htm$"),
    "ec.europa.eu": re.compile(r"^/eurostat/web/products-euro-indicators/w/\d+-\d{8}-[a-z]+/?$"),
}
RISK = re.compile(
    r"\b(?:militar\w*|wars?|conflict\w*|attack\w*|casualt\w*|kill\w*|death\w*|"
    r"terror\w*|alleg\w*|fraud\w*|criminal\w*|sanction\w*|electoral|elections?|"
    r"leak\w*|disput\w*|lawsuits?|enforcement|forecast\w*|predict\w*|"
    r"tariffs?|politic\w*|recommend\w*|buy|sell|investment advice|strategic outlook|ns.rei.001)\b",
    re.IGNORECASE,
)


def eligible_for_automation(draft, evidence, sources, verification, original_headline, *, now=None):
    if len(evidence) != 1 or len(sources) != 1 or draft.get("format", "signal") != "signal":
        return False
    now = now or datetime.now(timezone.utc)
    url, published = sources[0]
    parsed = urlsplit(url)
    pattern = ALLOWLIST.get(parsed.hostname)
    if (not pattern or parsed.scheme != "https" or parsed.query or
            not pattern.fullmatch(parsed.path) or url != evidence[0].url):
        return False
    if not published or not now - timedelta(days=4) <= published <= now:
        return False
    claims = [c["text"] for c in draft["claims"]]
    body = " ".join([original_headline, draft["headline"], *claims])
    return (
        2 <= len(claims) <= 6
        and len(body) <= 2600
        and not RISK.search(body)
        and verification.get("headlineVerdict") == "supported"
        and verification.get("publicationRisk") == ("routine_official_announcement" if parsed.hostname in {"www.sebi.gov.in", "www.mediaoffice.ae"} else "routine_official_statistics")
    )
