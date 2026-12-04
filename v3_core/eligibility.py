"""Conservative eligibility boundary; no model-supplied official-source bypass."""
from urllib.parse import urlsplit
from .policy import Story, evaluate, Assessment, Decision, canonical_url

# Curated ownership groups, not arbitrary hostname-derived independence.
OWNERS = {
    "www.ecb.europa.eu": "ecb",
    "ecb.europa.eu": "ecb",
    "www.federalreserve.gov": "federal_reserve",
    "federalreserve.gov": "federal_reserve",
}
def assess_candidate(headline, urls, *, verified=False, reviewed_categories=None,
                     corroboration_reviewed=False, disputed=True, excluded=False):
    if excluded:
        return Assessment(Decision.REJECTED, ("previously_excluded",))
    if reviewed_categories is None or not corroboration_reviewed:
        return Assessment(Decision.MANUAL_REVIEW, ("classification_or_corroboration_missing",))
    try:
        normalized = tuple(canonical_url(u) for u in urls)
        groups = tuple(OWNERS.get(urlsplit(u).hostname) for u in normalized)
        if any(g is None for g in groups) or any(urlsplit(u).scheme != "https" for u in normalized):
            return Assessment(Decision.MANUAL_REVIEW, ("unregistered_source",))
    except (ValueError, TypeError):
        return Assessment(Decision.MANUAL_REVIEW, ("invalid_source_url",))
    # Single-source exceptions require a separately reviewed official announcement contract.
    return evaluate(Story(headline, normalized, groups, False, frozenset(reviewed_categories),
                          disputed=disputed, verified_claims=verified))
