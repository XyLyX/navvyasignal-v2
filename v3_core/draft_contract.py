"""Private draft contract; source headlines alone are not sufficient evidence."""
from dataclasses import dataclass
from .policy import canonical_url

@dataclass(frozen=True)
class Evidence:
    url: str
    excerpt: str

def validate_draft(payload, evidence):
    if not isinstance(payload, dict):
        raise ValueError("Expected draft object")
    allowed = {canonical_url(e.url) for e in evidence if len(e.excerpt.strip()) >= 100}
    if not allowed:
        raise ValueError("Full source evidence required")
    headline = payload.get("headline")
    claims = payload.get("claims")
    if not isinstance(headline,str) or not headline.strip() or not isinstance(claims,list) or not claims:
        raise ValueError("Missing headline or claims")
    checked = []
    for claim in claims:
        if not isinstance(claim,dict) or not isinstance(claim.get("text"),str) or not claim["text"].strip():
            raise ValueError("Invalid claim")
        urls = claim.get("sources")
        if not isinstance(urls,list) or not urls or not all(isinstance(u,str) and canonical_url(u) in allowed for u in urls):
            raise ValueError("Claim lacks supplied source evidence")
        checked.append({"text":claim["text"].strip(), "sources":list(dict.fromkeys(canonical_url(u) for u in urls))})
    return {"headline":headline.strip(),"claims":checked,"status":"manual_review"}
