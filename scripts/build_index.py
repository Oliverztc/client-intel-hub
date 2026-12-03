#!/usr/bin/env python3
"""Validate data/ files and rebuild data/index.json."""
import json, glob, os, re, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
TYPES = {"产品","营销","渠道","组织","业绩","风险","战略"}
KIND = {"official","media"}; CONF = {"已读原文","仅见标题"}; DIR = {"利好","中性","承压","利空"}
FIELDS = ["client_id","brand","sub_brand","date","type","title","summary","url","source","source_kind","confidence","direction","follow_ups"]
errs = []
def chk_event(f, n, e):
    for k in FIELDS:
        if k not in e: errs.append(f"{f}:{n} missing {k}")
    if e.get("type") not in TYPES: errs.append(f"{f}:{n} bad type")
    if e.get("source_kind") not in KIND: errs.append(f"{f}:{n} bad source_kind")
    if e.get("confidence") not in CONF: errs.append(f"{f}:{n} bad confidence")
    if e.get("direction") not in DIR: errs.append(f"{f}:{n} bad direction")
    if not str(e.get("url","")).startswith("http"): errs.append(f"{f}:{n} bad url")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("date",""))): errs.append(f"{f}:{n} bad date")
    if len(e.get("title","")) > 40: errs.append(f"{f}:{n} title >40")
    if not isinstance(e.get("follow_ups"), list): errs.append(f"{f}:{n} follow_ups not list")
dates = []
for f in sorted(glob.glob(os.path.join(D, "events", "events_*.jsonl"))):
    ymd = re.search(r"events_(\d{8})", f).group(1)
    evs = []
    with open(f, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip(): continue
            try: e = json.loads(line)
            except Exception as x: errs.append(f"{f}:{n} json {x}"); continue
            chk_event(os.path.basename(f), n, e); evs.append(e)
    runf = os.path.join(D, "runs", f"run_{ymd}.json")
    run = json.load(open(runf, encoding="utf-8")) if os.path.exists(runf) else {}
    bytype = {}
    for e in evs: bytype[e["type"]] = bytype.get(e["type"], 0) + 1
    dates.append({"date": f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}",
                  "events": f"data/events/events_{ymd}.jsonl",
                  "run": f"data/runs/run_{ymd}.json" if run else None,
                  "scanned_clients": run.get("扫描客户数"), "hits": len(evs), "by_type": bytype})
for f in glob.glob(os.path.join(D, "runs", "*.json")) + glob.glob(os.path.join(D, "reference", "*.json")):
    try: json.load(open(f, encoding="utf-8"))
    except Exception as x: errs.append(f"{f} json {x}")
ref = {}
for name in ["listing_check.json", "calendar_overseas.json"]:
    p = os.path.join(D, "reference", name)
    if os.path.exists(p):
        j = json.load(open(p, encoding="utf-8"))
        ref[name.split(".")[0]] = {"path": f"data/reference/{name}", "updated_at": j.get("updated_at") if isinstance(j, dict) else None}
if errs:
    print("VALIDATION FAILED:"); print("\n".join(errs)); sys.exit(1)
dates.sort(key=lambda x: x["date"], reverse=True)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds")
idx = {"updated_at": now, "timezone": "Asia/Shanghai", "latest_date": dates[0]["date"] if dates else None, "dates": dates, "reference": ref}
json.dump(idx, open(os.path.join(D, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("OK", len(dates), "days")
