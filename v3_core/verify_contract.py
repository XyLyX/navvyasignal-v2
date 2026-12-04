"""Verification results never grant publication authority in shadow mode."""
from .draft_contract import validate_draft

def assess(draft,evidence,result):
    checked=validate_draft(draft,evidence)
    if not isinstance(result,dict) or not isinstance(result.get("claims"),list):
        raise ValueError("Invalid verification response")
    claims=result["claims"]
    if len(claims)!=len(checked["claims"]):
        raise ValueError("Incomplete verification")
    indices = [claim.get("index") for claim in claims if isinstance(claim,dict)]
    if any(type(index) is not int for index in indices) or sorted(indices) != list(range(len(claims))):
        raise ValueError("Claim mapping mismatch")
    claims = sorted(claims, key=lambda claim: claim["index"])
    for claim in claims:
        if claim.get("verdict") not in ("supported","unsupported","uncertain"):
            raise ValueError("Unknown verdict")
        if not isinstance(claim.get("reason"),str) or not claim["reason"].strip():
            raise ValueError("Missing verification rationale")
    decision="rejected" if any(c["verdict"]=="unsupported" for c in claims) else "manual_review"
    return {"decision":decision,"claims":claims,"all_supported":all(c["verdict"]=="supported" for c in claims)}
