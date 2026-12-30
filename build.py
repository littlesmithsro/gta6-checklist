#!/usr/bin/env python3
"""Zloží data/part*.json do jedného samostatného index.html."""
import json, glob, os, re, sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")

CATEGORY_ORDER = [
    "completion", "story", "side", "strangers", "stat-boosts",
    "crime", "safes", "collectibles", "stunts", "races", "activities",
    "easter-eggs", "vehicles", "weapons", "animals",
]
KNOWN = set(CATEGORY_ORDER)

def slugify(s):
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80] or "p1"

def load_items():
    items, seen = [], {}
    for path in sorted(glob.glob(os.path.join(DATA_DIR, "part*.json"))):
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        if isinstance(raw, dict):
            raw = raw.get("items", [])
        for it in raw:
            if not isinstance(it, dict) or not it.get("name"):
                continue
            cat = (it.get("category") or "misc").strip()
            iid = (it.get("id") or "").strip() or f"{cat}-{slugify(it['name'])}"
            if iid in seen:  # duplicitné ID → dosuffixuj
                n = seen[iid] + 1
                seen[iid] = n
                iid = f"{iid}-{n}"
            else:
                seen[iid] = 1
            items.append({
                "id": iid,
                "category": cat,
                "name": str(it["name"]).strip(),
                "character": str(it.get("character") or "").strip(),
                "chapter": str(it.get("chapter") or "").strip(),
                "unlock": str(it.get("unlock") or "").strip(),
                "location": str(it.get("location") or "").strip(),
                "details": str(it.get("details") or "").strip(),
                "source": str(it.get("source") or "").strip(),
                "mapUrl": str(it.get("mapUrl") or "").strip(),
            })
    order = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    items.sort(key=lambda x: (order.get(x["category"], 99), x["category"], x["name"].lower()))
    return items

def main():
    items = load_items()
    if not items:
        print("CHYBA: žiadne položky v data/part*.json", file=sys.stderr)
        sys.exit(1)
    counts = Counter(i["category"] for i in items)
    unknown = [c for c in counts if c not in KNOWN]
    # REPORT.md
    lines = ["# GTA VI checklist — dátová správa", "",
             f"Celkom položiek: **{len(items)}**", "",
             "| Kategória | Počet |", "|---|---|"]
    for c in CATEGORY_ORDER:
        if counts.get(c):
            lines.append(f"| {c} | {counts[c]} |")
    for c in unknown:
        lines.append(f"| {c} (neznáma kategória!) | {counts[c]} |")
    lines += ["",
              "## Zdrojové pokrytie",
              f"- Položky so zdrojom: {sum(1 for i in items if i['source'])} / {len(items)}",
              f"- Položky s lokáciou: {sum(1 for i in items if i['location'])} / {len(items)}"]
    with open(os.path.join(DATA_DIR, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    with open(os.path.join(BASE, "template.html"), encoding="utf-8") as f:
        tpl = f.read()
    payload = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    html = tpl.replace("/*__DATA_JSON__*/", payload)
    out = os.path.join(BASE, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"index.html: {len(items)} položiek, {os.path.getsize(out)//1024} KB")
    for c in CATEGORY_ORDER:
        if counts.get(c):
            print(f"  {c}: {counts[c]}")
    for c in unknown:
        print(f"  POZOR neznáma kategória: {c}: {counts[c]}")

if __name__ == "__main__":
    main()
