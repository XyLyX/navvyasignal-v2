"""Read-only snapshot contract. No production deployment authority."""
import hashlib,json

def build_snapshot(rows):
    entries=[]
    seen=set()
    for row in rows:
        rid,story_id,headline,region,themes,body,content_hash,approved_at=row
        if hashlib.sha256(body.encode("utf-8")).hexdigest()!=content_hash:
            raise ValueError("Revision hash mismatch")
        if str(story_id) in seen:
            raise ValueError("Duplicate story")
        seen.add(str(story_id))
        draft=json.loads(body)
        if not isinstance(draft.get("claims"),list) or not draft["claims"]:
            raise ValueError("Missing claims")
        entries.append({"id":str(story_id),"revision_id":str(rid),"headline":headline,"region":region,"themes":list(themes),"claims":draft["claims"],"content_hash":content_hash,"approved_at":approved_at.isoformat(),"slug":"signal-"+str(story_id)})
        format_name = draft.get("format", "signal")
        if format_name not in ("signal", "insight", "long_read", "briefing"):
            raise ValueError("Unsupported editorial format")
        if format_name != "signal":
            entries[-1]["format"] = format_name
    entries.sort(key=lambda e:(e["approved_at"],e["id"]),reverse=True)
    payload=json.dumps({"schema":"v3-preview-1","entries":entries},ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return payload,hashlib.sha256(payload.encode("utf-8")).hexdigest()
