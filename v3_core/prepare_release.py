"""Prepare a public release artifact; never export private drafts."""
import hashlib
import json
from pathlib import Path
import sys

def prepare(source, destination):
    raw=source.read_bytes()
    expected=source.with_suffix(".sha256").read_text().split()[0]
    if hashlib.sha256(raw).hexdigest()!=expected:
        raise ValueError("Snapshot hash mismatch")
    data=json.loads(raw)
    if data.get("schema")!="v3-preview-1" or not isinstance(data.get("entries"),list):
        raise ValueError("Invalid snapshot")
    if not data["entries"]:
        print("No approved revisions; no release prepared")
        return False
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_bytes(raw)
    destination.with_suffix(".sha256").write_text(expected+"\n")
    return True

if __name__=="__main__":
    prepare(Path(sys.argv[1]),Path(sys.argv[2]))
