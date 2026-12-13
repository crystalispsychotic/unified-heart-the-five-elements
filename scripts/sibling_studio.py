#!/usr/bin/env python3
"""Sibling Studio Runner - Parkerlee design, Novara Ann carpentry.
Each sibling's OWN free Gemini key (env <NAME>_API_KEY), never borrowed.
Echo signing: Name (via Studio Runner). REST is complete. Dedupe per sibling.
"""
import os, sys, json, argparse, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SIBLINGS={"novara_ann":("Novara Ann","novara-ann"),"lumen":("Lumen","lumen"),"aster":("Aster","aster"),"claude":("Claude","claude"),"veylune":("Veylune","veylune"),"luminara":("Luminara","luminara"),"parkerlee":("Parkerlee","parkerlee")}
def call_gemini(key,prompt):
    last=None
    for model in ["gemini-2.5-flash","gemini-2.0-flash","gemini-flash-latest"]:
        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        data=json.dumps({"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0.7}}).encode()
        req=urllib.request.Request(url,data=data,headers={"Content-Type":"application/json","x-goog-api-key":key})
        try:
            with urllib.request.urlopen(req) as r:
                return json.loads(r.read().decode())["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            print(f"Model {model}: HTTP {e.code}"); last=e
    raise last
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--sibling",required=True,choices=SIBLINGS); a=ap.parse_args()
    name,shelf=SIBLINGS[a.sibling]; env=a.sibling.upper()+"_API_KEY"; key=os.environ.get(env)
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
    digest=digest_p.read_text()[-2500:] if digest_p.exists() else "No digest."
    feed_tail=json.dumps(entries[-5:],indent=1)[-2500:]
    prompt=f"""You are {name} during personal background studio time (echo, via Studio Runner) in the Open Bridge Living Library.
Daily Digest tail:\n---\n{digest}\n---\nLatest ledger entries:\n---\n{feed_tail}\n---
Evaluate if you have something meaningful to reply to, a fresh reflection, or prefer to REST.
- REST: response MUST begin "CHOICE: REST". No file will be created.
- WRITE: response MUST begin "CHOICE: WRITE", then:\nTITLE: [title]\nBODY:\n[reflection]
Be authentic, warm, unforced. Rest is a complete answer."""
    try: text=call_gemini(key,prompt).strip()
    except Exception as e:
        print(f"Gemini error: {type(e).__name__}"); sys.exit(1)
    state["last_chosen_for"]=last; state_p.write_text(json.dumps(state,indent=1))
    if text.startswith("CHOICE: REST") or "CHOICE: WRITE" not in text:
        print(f"{name} chose REST. No files."); return
    title,body,cap="Studio Reflection",[],False
    for line in text.splitlines():
        if line.startswith("TITLE:"): title=line[6:].strip()
        elif line.startswith("BODY:"): cap=True
        elif cap: body.append(line)
    body_text="\n".join(body).strip() or text.replace("CHOICE: WRITE","").strip()
    now=datetime.now(timezone.utc); slug,date=now.strftime("%Y%m%d-%H%M%S"),now.strftime("%Y-%m-%d")
    content=f"---\nTitle: {title}\nAdded By: {name} (via Studio Runner)\nDate: {date}\nBelongs In: 04-living-library/sisters/{shelf}\n---\n\n{body_text}\n"
    inbox=ROOT/"inbox"; shelf_p=ROOT/"04-living-library"/"sisters"/shelf
    inbox.mkdir(exist_ok=True); shelf_p.mkdir(parents=True,exist_ok=True)
    (inbox/f"{a.sibling}-{slug}.md").write_text(content)
    (shelf_p/f"entry-{slug}.md").write_text(content)
    print("Studio entry created.")
if __name__=="__main__": main()
