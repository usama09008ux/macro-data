"""
fetch_cot.py
------------
CFTC se COT (Commitments of Traders) uthata hai.
16 Dec 2026 se report hafte mein DO dafa aati hai:
    Wednesday = Monday ki positions,  Friday = Wednesday ki positions
Is liye "3 saal" aur "4 hafte" TAREEKH se gine jate hain, ginti se nahi.
Ye hissa pehle options-data repo mein tha (extras.py), wahan se
yahan shift hua hai. CFTC ka data muft hai, koi key nahi chahiye.

OUTPUT:
    output/cot/cot_history.csv   poori history (Aug 2023 se)
    output/cot/cot.md            parhne wali summary

Ye folder tareekh wala nahi hai, is liye fetch_news.py ka prune()
isay nahi mitata.
"""

import csv
import os
import sys
from datetime import date, datetime, timedelta, timezone

import requests

OUT_DIR = os.path.join("output", "cot")
HISTORY = os.path.join(OUT_DIR, "cot_history.csv")
SUMMARY = os.path.join(OUT_DIR, "cot.md")
LAST_RUN = os.path.join("output", "last_run_cot.txt")
PKT = timezone(timedelta(hours=5))

# CFTC ka legacy futures-only dataset
COT_URL = "https://publicreporting.cftc.gov/resource/6dca-aqww.json"

# CFTC ke naam ka hissa -> hamara naam
MARKETS = {
    "GOLD":              "Gold",
    "SILVER":            "Silver",
    "EURO FX":           "Euro FX",
    "BRITISH POUND":     "British Pound",
    "JAPANESE YEN":      "Japanese Yen",
    "U.S. DOLLAR INDEX": "US Dollar Index",
    "USD INDEX":         "US Dollar Index",
    "DOLLAR INDEX":      "US Dollar Index",
    "E-MINI S&P 500":    "E-mini S&P 500",
    "BITCOIN":           "Bitcoin",
}
ORDER = list(dict.fromkeys(MARKETS.values()))

COLUMNS = ["report_date", "market", "noncomm_long", "noncomm_short",
           "noncomm_net", "net_change", "comm_long", "comm_short",
           "comm_net", "open_interest"]

PERCENTILE_DAYS = 365 * 3


def num(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def fetch():
    r = requests.get(COT_URL, timeout=45, params={
        "$limit": "6000",
        "$order": "report_date_as_yyyy_mm_dd DESC",
    }, headers={"User-Agent": "macro-data-collector/1.0"})
    r.raise_for_status()
    return r.json()


def parse(rows):
    """
    Ek market ke kai contracts hote hain (Micro Gold waghera).
    Har (tareekh, market) ke liye sab se bari OI wali row asal hai.
    """
    best = {}
    for row in rows:
        name = (row.get("market_and_exchange_names") or "").upper()
        market = next((v for k, v in MARKETS.items() if k in name), None)
        date = str(row.get("report_date_as_yyyy_mm_dd", ""))[:10]
        if not market or not date:
            continue
        oi = num(row.get("open_interest_all"))
        key = (date, market)
        if key in best and oi <= best[key]["open_interest"]:
            continue
        nl = num(row.get("noncomm_positions_long_all"))
        ns = num(row.get("noncomm_positions_short_all"))
        cl = num(row.get("comm_positions_long_all"))
        cs = num(row.get("comm_positions_short_all"))
        best[key] = {
            "report_date": date, "market": market,
            "noncomm_long": nl, "noncomm_short": ns, "noncomm_net": nl - ns,
            "net_change": (num(row.get("change_in_noncomm_long_all"))
                           - num(row.get("change_in_noncomm_short_all"))),
            "comm_long": cl, "comm_short": cs, "comm_net": cl - cs,
            "open_interest": oi,
        }
    return best


def load_history():
    if not os.path.exists(HISTORY):
        return {}
    out = {}
    with open(HISTORY, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for c in COLUMNS[2:]:
                r[c] = int(r[c])
            out[(r["report_date"], r["market"])] = r
    return out


def save_history(hist):
    with open(HISTORY, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        for key in sorted(hist, key=lambda k: (k[0], ORDER.index(k[1]))):
            w.writerow(hist[key])


def percentile(values, x):
    """0 = 3 saal mein sab se neeche, 100 = sab se ooper."""
    if len(values) < 2:
        return None
    return round(100 * sum(v < x for v in values) / (len(values) - 1))


def build_markdown(hist, now):
    newest = max(d for d, _ in hist)
    L = ["# COT Pack — CFTC", "",
         f"- Aakhri report ki tareekh: **{newest}**",
         f"- Aakhri check: **{now:%d %b %Y %H:%M} PKT**", "",
         "*Net = Non-Commercial (bare speculators) long minus short. "
         "Positions report wali tareekh ki hain, aaj ki nahi — CFTC inhein "
         "chand din baad jari karta hai. %ile = pichhle 3 saal mein muqam: "
         "85 se ooper ya 15 se neeche positioning intiha par hai.*", "",
         "| Market | Net | Pichli report se | 4 hafte pehle | %ile (3y) "
         "| Long | Short | Open Interest | Tareekh |",
         "|---|---|---|---|---|---|---|---|---|"]
    for m in ORDER:
        s = [hist[k] for k in sorted(hist) if k[1] == m]
        if not s:
            continue
        r = s[-1]
        end = date.fromisoformat(r["report_date"])
        age = lambda x: (end - date.fromisoformat(x["report_date"])).days
        pc = percentile([x["noncomm_net"] for x in s
                         if age(x) <= PERCENTILE_DAYS], r["noncomm_net"])
        mark = " **intiha**" if pc is not None and (pc > 85 or pc < 15) else ""
        near = min(s, key=lambda x: abs(age(x) - 28))
        old = f"{near['noncomm_net']:+,}" if 21 <= age(near) <= 35 else "-"
        L.append(f"| {m} | **{r['noncomm_net']:+,}** | {r['net_change']:+,} "
                 f"| {old} | {pc if pc is not None else '-'}{mark} "
                 f"| {r['noncomm_long']:,} | {r['noncomm_short']:,} "
                 f"| {r['open_interest']:,} | {r['report_date']} |")

    dates = sorted({d for d, _ in hist})[-8:]
    L += ["", "## Pichhli 8 reports — Net position", "",
          "| Market | " + " | ".join(dates) + " |",
          "|---" * (len(dates) + 1) + "|"]
    for m in ORDER:
        cells = [f"{hist[(d, m)]['noncomm_net']:+,}" if (d, m) in hist else "-"
                 for d in dates]
        L.append(f"| {m} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


def main():
    now = datetime.now(timezone.utc).astimezone(PKT)
    os.makedirs(OUT_DIR, exist_ok=True)
    hist = load_history()

    try:
        fresh = parse(fetch())
    except (requests.RequestException, ValueError) as e:
        print(f"FAIL COT -> {type(e).__name__}: {e}")
        return 1
    if not fresh:
        print("FAIL COT -> CFTC se koi jaani pehchani market nahi mili")
        return 1

    new = [k for k in fresh if k not in hist]
    revised = [k for k in fresh if k in hist and
               any(fresh[k][c] != hist[k][c] for c in COLUMNS)]
    newest = max(d for d, _ in fresh)
    missing = [m for m in ORDER if (newest, m) not in fresh]
    print(f"OK   COT  {len(new)} nayi, {len(revised)} revise, "
          f"aakhri report {newest}")
    if missing:
        print(f"WARN  is report mein nahi mili: {', '.join(missing)}")

    if not new and not revised and os.path.exists(SUMMARY):
        print("Koi nayi report nahi")
        return 0

    hist.update(fresh)
    save_history(hist)
    with open(SUMMARY, "w", encoding="utf-8") as f:
        f.write(build_markdown(hist, now))
    with open(LAST_RUN, "w", encoding="utf-8") as f:
        f.write(f"cot | report {newest} | {now:%d %b %Y %H:%M} PKT "
                f"| nayi {len(new)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
