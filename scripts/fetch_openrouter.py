"""Fetch OpenRouter usage history and model prices into CSV files for the dashboard.

Data sources (both official OpenRouter APIs):
  - Datasets API  /api/v1/datasets/rankings-daily  weekly tokens, top 50 models + "other"
    Licence CC BY 4.0. Cite: "Source: OpenRouter (openrouter.ai/rankings), as of {as_of}."
  - Models API    /api/v1/models                    list price per token for each model

Needs OPENROUTER_API_KEY, read from the environment or, on Windows, from the
user's saved environment variables. The key is never printed or written to disk.

Usage:  python scripts/fetch_openrouter.py
Writes: data/usage_weekly.csv, data/prices.csv, data/fetch_meta.json
"""
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BASE = "https://openrouter.ai/api/v1"
HISTORY_START = dt.date(2025, 1, 6)  # first Monday of 2025; the dataset starts 2025-01-01
CATEGORIES = [None, "programming"]  # None = all usage


def api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                key = winreg.QueryValueEx(h, "OPENROUTER_API_KEY")[0]
        except OSError:
            key = None
    if not key:
        sys.exit("OPENROUTER_API_KEY is not set. Create a key at openrouter.ai and save it as an environment variable.")
    return key


def get(path: str, params: dict | None = None, key: str | None = None) -> dict:
    url = f"{BASE}{path}" + ("?" + urllib.parse.urlencode(params) if params else "")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(20 * (attempt + 1))
                continue
            raise SystemExit(f"OpenRouter returned {e.code} for {path}: {e.read().decode()[:300]}")
    raise SystemExit("Gave up after repeated rate limits.")


def last_complete_sunday(today: dt.date) -> dt.date:
    # Monday=0 ... Sunday=6; the week containing today is incomplete
    return today - dt.timedelta(days=today.weekday() + 1)


def fetch_usage(key: str) -> tuple[list[dict], str]:
    end = last_complete_sunday(dt.date.today())
    rows, as_of = [], ""
    for cat in CATEGORIES:
        start = HISTORY_START
        while start <= end:
            chunk_end = min(start + dt.timedelta(weeks=52) - dt.timedelta(days=1), end)  # 364 days, whole weeks
            params = {"start_date": start.isoformat(), "end_date": chunk_end.isoformat(), "period": "week"}
            if cat:
                params["category"] = cat
            res = get("/datasets/rankings-daily", params, key)
            as_of = res.get("meta", {}).get("as_of", as_of)
            for r in res["data"]:
                rows.append({"category": cat or "all", "week_start": r["date"],
                             "model_slug": r["model_permaslug"], "tokens": int(r["total_tokens"])})
            start = chunk_end + dt.timedelta(days=1)
            time.sleep(2.5)  # stay well under 30 requests/minute
    return rows, as_of


def fetch_models() -> dict[str, dict]:
    res = get("/models")
    out = {}
    for m in res["data"]:
        mid, slug = m.get("id", ""), m.get("canonical_slug") or m.get("id", "")
        if ":" in mid:  # skip :batch, :free, :tee variants; keep the standard listing
            continue
        name = m.get("name", mid)
        name = name.split(": ", 1)[1] if ": " in name else name
        p = m.get("pricing", {}) or {}

        def per_m(field):
            v = p.get(field)
            try:
                f = float(v)
            except (TypeError, ValueError):
                return ""
            return "" if f < 0 else round(f * 1_000_000, 4)

        out[slug] = {"model_slug": slug, "model": name, "provider": slug.split("/")[0],
                     "input_per_m": per_m("prompt"), "output_per_m": per_m("completion"),
                     "cache_read_per_m": per_m("input_cache_read")}
    return out


def main():
    key = api_key()
    DATA.mkdir(exist_ok=True)
    models = fetch_models()
    usage, as_of = fetch_usage(key)

    for r in usage:
        slug = r["model_slug"]
        if slug == "other":
            r["model"], r["provider"] = "All other models", "other"
        else:
            r["model"] = models.get(slug, {}).get("model") or slug.split("/", 1)[-1]
            r["provider"] = slug.split("/")[0]

    cols = ["category", "week_start", "model_slug", "model", "provider", "tokens"]
    with open(DATA / "usage_weekly.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(sorted(usage, key=lambda r: (r["category"], r["week_start"], -r["tokens"])))

    # prices for every model that appears in the usage data, plus every Anthropic model
    used = {r["model_slug"] for r in usage}
    price_rows = [m for s, m in models.items() if s in used or m["provider"] == "anthropic"]
    pcols = ["model_slug", "model", "provider", "input_per_m", "output_per_m", "cache_read_per_m"]
    with open(DATA / "prices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=pcols)
        w.writeheader()
        w.writerows(sorted(price_rows, key=lambda r: (r["provider"], r["model"])))

    # append today's prices to a history file, one snapshot per day (re-runs replace that day)
    today = dt.date.today().isoformat()
    hist_path = DATA / "prices_history.csv"
    hcols = ["date"] + pcols
    old = []
    if hist_path.exists():
        with open(hist_path, newline="", encoding="utf-8") as f:
            old = [r for r in csv.DictReader(f) if r["date"] != today]
    with open(hist_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=hcols)
        w.writeheader()
        w.writerows(old + [{"date": today, **r} for r in price_rows])

    meta = {"usage_as_of": as_of, "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "usage_rows": len(usage), "price_rows": len(price_rows),
            "weeks": len({r["week_start"] for r in usage})}
    (DATA / "fetch_meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
