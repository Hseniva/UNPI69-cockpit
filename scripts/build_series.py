#!/usr/bin/env python3
"""Build data/series.json: day-by-day Meta rows so the cockpit can filter by date.

Usage
  python3 scripts/build_series.py --raw RAW_DIR

RAW_DIR holds Avinesh_Ads get_performance outputs (daily=true, since launch
until yesterday), pasted as returned:
  campaign_daily.json   level=campaign
  adsets_daily.json     level=adset
  ads_daily.json        level=ad
  ages_daily.json       level=campaign, breakdown=age
  platforms_daily.json  level=campaign, breakdown=publisher_platform
Only rows of the traffic campaign (CAMPAIGN_ID in update_cockpit.py) are kept.
"""
import argparse, datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update_cockpit import load_objects, metrics, theme_of, CAMPAIGN_ID, PLATFORM_NAMES, DATA


def rows(raw, name, extra):
    out = []
    for o in load_objects(os.path.join(raw, name)):
        if str(o.get("campaign_id")) != CAMPAIGN_ID:
            continue
        r = {"date": o["date_start"], **metrics(o)}
        r.update(extra(o))
        out.append(r)
    return sorted(out, key=lambda r: r["date"])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", required=True); a = ap.parse_args()
    s = {
        "updated_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).strftime("%Y-%m-%dT%H:%M+01:00"),
        "campaign_id": CAMPAIGN_ID,
        "daily": rows(a.raw, "campaign_daily.json", lambda o: {"reach": int(float(o.get("reach") or 0))}),
        "themes": rows(a.raw, "adsets_daily.json", lambda o: {"code": theme_of(o.get("adset_name"))}),
        "ads": rows(a.raw, "ads_daily.json", lambda o: {"ad_id": str(o.get("ad_id")), "ad_name": o.get("ad_name"), "theme": theme_of(o.get("adset_name"))}),
        "ages": rows(a.raw, "ages_daily.json", lambda o: {"age": o.get("age")}),
        "platforms": rows(a.raw, "platforms_daily.json", lambda o: {"platform": PLATFORM_NAMES.get(o.get("publisher_platform"), o.get("publisher_platform"))}),
    }
    json.dump(s, open(os.path.join(DATA, "series.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    d = s["daily"]
    print(f"series.json: {len(d)} jours ({d[0]['date']} → {d[-1]['date']}), {round(sum(r['spend'] for r in d),2)} €")

if __name__ == "__main__":
    main()
