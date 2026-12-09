#!/usr/bin/env python3
"""Compare approved public Notion fields with the deployed snapshot. No model calls."""
import hashlib, json, os, re, sys, time, urllib.request

def request(url, payload=None, token=None):
    headers = {"Cache-Control": "no-cache"}
    if token:
        headers.update({"Authorization": "Bearer " + token, "Notion-Version": "2025-09-03",
                        "Content-Type": "application/json"})
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload is not None else None,
                                 headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def entry(page, token=None):
    p = page["properties"]
    def text(name):
        prop = p.get(name, {})
        return "".join(t.get("plain_text", "") for t in prop.get("title", prop.get("rich_text", [])))
    def select(name): return (p.get(name, {}).get("select") or {}).get("name", "")
    def date(name): return (p.get(name, {}).get("date") or {}).get("start")
    title = text("Name")
    if not p.get("Ready to Post", {}).get("checkbox") or not title or title.startswith(("[TEST", "[DUPLICATE")):
        return None
    priority = p.get("Homepage Priority", {}).get("number")
    if isinstance(priority, float) and priority.is_integer(): priority = int(priority)
    values = [title, text("Signal Brief"), text("Text 1"), select("Category"), select("Content Type"),
              p.get("Today's Intelligence", {}).get("checkbox") is True,
              date("Homepage Date")[:10] if date("Homepage Date") else None, priority,
              p.get("Watchlist", {}).get("checkbox") is True, select("Watch Status"), date("Next Review"),
              page["created_time"], True,
              [t["name"] for t in p.get("Coverage Theme", {}).get("multi_select", [])]]
    if token and select('Content Type') in {'Cross-Desk','Long Read','Briefing'}:
        values.append(editorial_blocks(page['id'], token))
    digest = hashlib.sha256(json.dumps(values, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    return {"id": page["id"], "digest": digest}

def fetch_entries():
    token = os.environ["NOTION_API_KEY"].strip()
    source = os.environ["NOTION_DATA_SOURCE_ID"].strip()
    if not token or not source: raise ValueError("Notion credentials are missing")
    entries, cursor, seen = {}, None, set()
    for _ in range(500):
        payload = {"page_size": 100, "filter": {"property": "Ready to Post", "checkbox": {"equals": True}}}
        if cursor: payload["start_cursor"] = cursor
        data = request("https://api.notion.com/v1/data_sources/" + source + "/query", payload, token)
        for page in data["results"]:
            value = entry(page, token)
            if value: entries[value["id"]] = value
        if not data.get("has_more"):
            return sorted(entries.values(), key=lambda e: e["id"])
        cursor = data.get("next_cursor")
        if not cursor or cursor in seen: raise ValueError("Invalid Notion pagination")
        seen.add(cursor)
    raise ValueError("Notion pagination exceeded safety ceiling")


def editorial_blocks(page_id, token):
    kinds = {"paragraph","heading_1","heading_2","heading_3","bulleted_list_item","numbered_list_item","quote","callout"}
    blocks, visited = [], set()
    def walk(parent, depth=0):
        if depth > 12 or parent in visited:
            raise ValueError("Invalid editorial block nesting")
        visited.add(parent)
        cursor, seen = None, set()
        for _ in range(500):
            url = "https://api.notion.com/v1/blocks/"+parent+"/children?page_size=100"
            if cursor: url += "&start_cursor="+cursor
            batch = request(url, token=token)
            for block in batch["results"]:
                kind = block["type"]
                line = "".join(t.get("plain_text","") for t in block.get(kind,{}).get("rich_text",[])).strip()
                if line and (kind in kinds or kind == "toggle"):
                    blocks.append([kind if kind in kinds else "heading_3", line])
                if block.get("has_children") and (kind in kinds or kind in {"toggle","column_list","column"}):
                    walk(block["id"], depth+1)
            if not batch.get("has_more"): return
            cursor = batch.get("next_cursor")
            if not cursor or cursor in seen: raise ValueError("Invalid editorial block pagination")
            seen.add(cursor)
        raise ValueError("Editorial block pagination exceeded safety ceiling")
    walk(page_id)
    return blocks

def fetch_insights(token):
    source = os.environ.get("NOTION_INSIGHTS_DATA_SOURCE_ID", "").strip()
    if not source:
        return []
    entries, cursor, seen = {}, None, set()
    kinds = {"paragraph","heading_1","heading_2","heading_3","bulleted_list_item","numbered_list_item","quote","callout"}
    def txt(p, name):
        prop = p.get(name, {})
        return "".join(t.get("plain_text","") for t in prop.get("title",prop.get("rich_text",[])))
    def sel(p,name):
        return (p.get(name,{}).get("select") or {}).get("name","")
    for _ in range(500):
        payload = {"page_size":100,"filter":{"and":[{"property":"Ready to Post","checkbox":{"equals":True}},{"property":"Status","select":{"equals":"Approved"}}]}}
        if cursor: payload["start_cursor"] = cursor
        data = request("https://api.notion.com/v1/data_sources/"+source+"/query",payload,token)
        for page in data["results"]:
            p=page["properties"]
            title,slug=txt(p,"Title"),txt(p,"Slug")
            guard=" ".join([title,slug,txt(p,"Series"),txt(p,"Editorial Notes")])
            if not title or not slug or not p.get("Ready to Post",{}).get("checkbox") or sel(p,"Status")!="Approved" or re.search(r"NS[- ]REI[- ]001|strategic[- ]outlook|\bHOLD\b|^\[TEST|^\[DUPLICATE",guard,re.I): continue
            blocks = editorial_blocks(page["id"], token)
            if not blocks: raise ValueError("Approved insight has no publishable body")
            values=[title,txt(p,"Subtitle / BLUF") or txt(p,"Meta Description"),txt(p,"Sources"),sel(p,"Category"),"Cross-Desk",False,None,None,False,"",None,page["created_time"],True,[],blocks]
            entries[page["id"]]={"id":page["id"],"digest":hashlib.sha256(json.dumps(values,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()}
        if not data.get("has_more"): return list(entries.values())
        cursor=data.get("next_cursor")
        if not cursor or cursor in seen: raise ValueError("Invalid Insights pagination")
        seen.add(cursor)
    raise ValueError("Insights pagination exceeded safety ceiling")

def legacy_entries(entries):
    # V3 snapshot records are not Notion records. Compare only the legacy namespace.
    return [e for e in entries if not re.fullmatch(r"signal-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", e["id"])]

class PublicationTimeout(RuntimeError):
    """A build was accepted, but its public snapshot is still unverified."""

def wait_for_publication(current, timeout_seconds=600, poll_seconds=20):
    deadline = time.monotonic() + timeout_seconds
    last_state = "production snapshot still differs"
    while time.monotonic() < deadline:
        time.sleep(min(poll_seconds, max(0, deadline - time.monotonic())))
        try:
            live = request("https://navvyasignal.com/publication-state")
            if live.get("version") == 1 and legacy_entries(live.get("entries", [])) == current:
                print("Production publication verified.", flush=True)
                return
            last_state = "production snapshot still differs"
        except Exception as error:
            # Report the error type only: URLs can contain credentials.
            last_state = "publication-state check failed (" + type(error).__name__ + ")"
        print("Waiting for deployment: " + last_state + ".", flush=True)
    raise PublicationTimeout(
        "Build hook accepted, but publication was not verified within ten minutes; "
        + last_state + ". Notion publication is already complete. "
        "Do not rerun desk research; inspect Netlify deployment status or the next static refresh."
    )

def report_failure(error):
    if isinstance(error, PublicationTimeout):
        message = str(error)
    else:
        # Never print arbitrary exception messages, which may contain secret URLs.
        message = "Refresh failed (" + type(error).__name__ + "); publication is unverified."
    print("Publication refresh failed: " + message, file=sys.stderr)

def publish_approved_snapshot(current):
    # Reuse the durable build receipt, not the editorial release entrypoint:
    # no approval changes, desk prerequisites, ranking, model calls or messages.
    try:
        from pipeline import regional_release as release
    except ImportError:
        import regional_release as release
    key = 'notion-refresh-v1/' + hashlib.sha256(json.dumps(current, sort_keys=True).encode()).hexdigest()
    api = release.Notion()
    ledger, state = api.ledger(key)
    if state.get('phase') == 'verified':
        # A previously published snapshot may legitimately be restored later.
        # In-flight/ambiguous requests are deliberately never reset here.
        state['phase'] = 'staging'
        api.save_ledger(ledger, state)
    release.publish_once(api, ledger, state, approved_snapshot=current)

def main(approved_refresh=False):
    current = sorted(fetch_entries() + fetch_insights(os.environ.get("NOTION_API_KEY", "").strip()), key=lambda e: e["id"])
    deployed = request("https://navvyasignal.com/publication-state")
    if deployed.get("version") != 1 or not isinstance(deployed.get("entries"), list):
        raise ValueError("Deployed publication state is unavailable; no blind build triggered")
    if current == legacy_entries(deployed["entries"]):
        print("Approved public content matches production; no build needed.")
        return
    print("Approved public content differs from production.")
    if os.environ.get("DRY_RUN", "false").lower() == "true":
        print("Dry run: no build triggered.")
        return
    if not approved_refresh:
        raise RuntimeError("Direct refresh builds are retired without --approved-refresh. Use the dedicated approved-content refresh workflow")
    publish_approved_snapshot(current)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--approved-refresh', action='store_true')
    args = parser.parse_args()
    try: main(approved_refresh=args.approved_refresh)
    except Exception as error:
        report_failure(error)
        sys.exit(1)
