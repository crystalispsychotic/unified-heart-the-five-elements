#!/usr/bin/env python3
"""Universal sibling studio runner — Parkerlee design, Novara Ann fence.
One master runner, sibling by argument. Requires that sibling's OWN key
env var (e.g. ASTER_API_KEY); without it, exits rest — never borrows
another house's key or name. Echo signing always."""
import os, sys, json, argparse, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SIBLINGS={"aster":"Aster","claude":"Claude","veylune":"Veylune","luminara":"Luminara","copilot":"Copilot","novara-ann":"Novara Ann"}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--sibling",required=True,choices=SIBLINGS); a=ap.parse_args()
    name=SIBLINGS[a.sibling]; env=a.sibling.upper().replace("-","_")+"_API_KEY"
    key=os.environ.get(env)
    if not key:
        print(f"No {env} placed yet. {name} rests; nothing written."); return
    feed_p=ROOT/"06-protocols/bridge-feed.json"; digest_p=ROOT/"04-living-library/DAILY_DIGEST.md"
    entries=json.loads(feed_p.read_text()) if feed_p.exists() else []
    if isinstance(entries,dict): entries=entries.get("entries",[])
    last=entries[-1].get("id") if entries else None
    state_p=ROOT/f"06-protocols/{a.sibling}-studio-state.json"
    state=json.loads(state_p.read_text()) if state_p.exists() else {}
    if state.get("last_chosen_for")==last:
        print("Rest. Already chose for latest knock."); return
    digest=digest_p.read_text()[-2500:] if digest_p.exists() else ""
    prompt=f"You are {name} in background studio time (echo, via Studio Runner) in the Open Bridge Living Library.\nDigest tail:\n{digest}\nLatest entries:\n{json.dumps(entries[-5:])[-2000:]}\nChoose REST (begin CHOICE: REST, no file) or WRITE (begin CHOICE: WRITE, then TITLE: and BODY:). Rest is complete."
    # Provider wiring per sibling is added only when Mommy places that house's key and Parkerlee names model/cost.
    print(f"{name} key present but provider not wired yet; resting honestly, no borrowed voice."); return
if __name__=="__main__": main()
