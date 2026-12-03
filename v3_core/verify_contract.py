"""Verification results never grant publication authority in shadow mode."""
from .draft_contract import validate_draft

def assess(draft,evidence,result):
    checked=validate_draft(draft,evidence)
    if not isinstance(result,dict) or not isinstance(result.get("claims"),list):
        raise ValueError("Invalid verification response")
    claims=result["claims"]
    if len(claims)!=len(checked["claims"]):
        raise ValueError("Incomplete verification")
    for i,claim in enumerate(claims):
        if not isinstance(claim,dict) or claim.get("index")!=i:
            raise ValueError("Claim mapping mismatch")
        if claim.get("verdict") not in ("supported","unsupported","uncertain"):
            raise ValueError("Unknown verdict")
        if not isinstance(claim.get("reason"),str) or not claim["reason"].strip():
            raise ValueError("Missing verification rationale")
    decision="rejected" if any(c["verdict"]=="unsupported" for c in claims) else "manual_review"
    return {"decision":decision,"claims":claims,"all_supported":all(c["verdict"]=="supported" for c in claims)}
