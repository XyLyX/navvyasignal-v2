"""Verify an exact public snapshot before a delivery receipt can be issued."""
import hashlib
import json
import time
import urllib.request
from urllib.parse import urlsplit

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def verify_live(url, expected_hash, revision_id, *, attempts=6, delay=10):
    p=urlsplit(url)
    if p.scheme!="https" or p.hostname!="navvyasignal.com" or p.username or p.password or p.port not in (None,443):
        raise ValueError("Unexpected publication destination")
    opener=urllib.request.build_opener(NoRedirect())
    for attempt in range(attempts):
        try:
            request=urllib.request.Request(url,headers={"Cache-Control":"no-cache","Accept":"application/json"})
            with opener.open(request,timeout=15) as response:
                raw=response.read(8*1024*1024+1)
            if len(raw)>8*1024*1024:
                raise ValueError("Snapshot exceeds limit")
            if hashlib.sha256(raw).hexdigest()==expected_hash:
                data=json.loads(raw)
                if data.get("schema")=="v3-preview-1" and any(e.get("revision_id")==str(revision_id) for e in data.get("entries",[])):
                    return True
        except (OSError,ValueError):
            pass
        if attempt+1<attempts:
            time.sleep(delay)
    return False
