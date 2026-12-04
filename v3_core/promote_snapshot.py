"""Prepare an atomic Git promotion; caller must invoke fenced deployment separately."""
import hashlib
import json
import subprocess
from pathlib import Path

def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()

def promote(source, expected_head):
    raw=source.read_bytes()
    digest=source.with_suffix(".sha256").read_text().strip()
    if hashlib.sha256(raw).hexdigest()!=digest:
        raise ValueError("Snapshot integrity failure")
    data=json.loads(raw)
    if data.get("schema")!="v3-preview-1" or not isinstance(data.get("entries"), list):
        raise ValueError("Invalid approved snapshot")
    if git("branch","--show-current")!="release/v2-english" or git("rev-parse","HEAD")!=expected_head or git("status","--porcelain"):
        raise RuntimeError("Production checkout not clean or head changed")
    target=Path("navvyasignal-v2-starter/public/v3-approved/snapshot.json")
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(raw)
    target.with_suffix(".sha256").write_text(digest+"\n")
    git("add",str(target),str(target.with_suffix(".sha256")))
    if not git("diff","--cached","--name-only"):
        return None
    git("commit","-m","Publish approved V3 snapshot "+digest)
    git("push","origin","HEAD:refs/heads/release/v2-english")
    return git("rev-parse","HEAD")
