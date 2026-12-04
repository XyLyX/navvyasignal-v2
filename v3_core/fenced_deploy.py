"""Deploy the validated production commit through the shared publication lease."""
from datetime import datetime, timezone
import os
import re
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

from pipeline import code_deploy_receipt as receipt
from pipeline import publication_lease_gate as gate


def deploy(expected):
    if not re.fullmatch(r"[0-9a-f]{40}", expected):
        raise ValueError("Expected production commit missing")
    command = ["git", "-C", str(Path(os.environ["GITHUB_WORKSPACE"]) / "production"), "ls-remote", "origin", "refs/heads/release/v2-english"]
    current = subprocess.check_output(command, text=True).split()[0]
    if current != expected:
        raise RuntimeError("Production head moved before deployment")
    hook = os.environ["V2_NETLIFY_BUILD_HOOK"].strip()
    if not re.fullmatch(r"https://api\.netlify\.com/build_hooks/[A-Za-z0-9]+", hook):
        raise ValueError("Configured build hook invalid")
    if not gate.required():
        raise RuntimeError("Production publication lease is required")
    before = receipt.baseline()
    stamp = datetime.now(timezone.utc)
    client, handle = gate.claim(gate.code_fingerprint(expected, stamp.isoformat()))
    gate.reserve(client, handle)
    started_at = datetime.now(timezone.utc)
    try:
        with urlopen(Request(hook, data=b"", method="POST"), timeout=25) as response:
            if response.status not in (200, 201, 202):
                raise RuntimeError("Build hook rejected the request")
        deploy_id = receipt.verify(expected, before, started_at, timeout=535)
    except Exception:
        gate.ambiguous(client, handle)
        raise
    gate.verified(client, handle)
    print(f"Verified Netlify production deployment: {deploy_id} for {expected}", flush=True)


if __name__ == "__main__":
    deploy(os.environ["TARGET_COMMIT"])
