"""Generate private LinkedIn drafts from the approved snapshot only."""
import json,sys,hashlib
from pathlib import Path

def generate(source,target):
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=source.with_suffix(".sha256").read_text().strip():
        raise ValueError("Snapshot checksum mismatch")
    snapshot=json.loads(raw)
    if snapshot["schema"]!="v3-preview-1":
        raise ValueError("Unexpected schema")
    target.mkdir(parents=True,exist_ok=True)
    for entry in snapshot["entries"]:
        slug=entry["slug"]
        if not __import__("re").fullmatch(r"signal-[0-9a-f-]{36}",slug):
            raise ValueError("Invalid slug")
        claims=[c["text"] for c in entry["claims"]]
        url="https://navvyasignal.com/signals/"+slug
        body=entry["headline"]+"\n\n"+"\n\n".join(claims[:2])+"\n\nRead the full signal: "+url+"\n\n#NavvyaSignal"
        (target/(slug+".txt")).write_text(body,encoding="utf-8")
    print("Private LinkedIn drafts:",len(snapshot["entries"]))

if __name__=="__main__":
    generate(Path(sys.argv[1]),Path(sys.argv[2]))
