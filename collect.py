#!/usr/bin/env python3
"""Parsuje už stiahnuté PowerPyx/MapGenie/tracker zdroje do part*.json položiek."""
import re, os, json, html as H, glob

BASE = "/Users/radovankovacik/hermes-work/gta6-checklist"
RAW = BASE + "/raw"
DATA_RAW = BASE + "/data/raw"
DATA = BASE + "/data"
CACHE = "/Users/radovankovacik/.hermes/cache/web"

def clean(x):
    x = re.sub(r'<img[^>]*>', '', x, flags=re.I)
    x = re.sub(r'<[^>]+>', ' ', x)
    x = H.unescape(x)
    return re.sub(r'\s+', ' ', x).strip()

def seg(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    m = re.search(r'class="entry-content[^"]*"', t)
    s = t[m.start():] if m else t
    e = re.search(r'« Prev|For all other|That’s all|Leave a Reply|Filed Under', s)
    if e: s = s[:e.start()]
    return s

def blocks(path):
    s = seg(path)
    out = []
    for mm in re.finditer(r'<(h2|h3|h4|p|li)[^>]*>(.*?)</\1>', s, re.S|re.I):
        tx = clean(mm.group(2))
        if tx: out.append((mm.group(1).lower(), tx))
    return out

def lblocks(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    m = re.search(r'class="entry-content[^"]*"', t)
    s = t[m.start():] if m else t
    return s

ITEMS = []
def add(cat, name, source, location="", details="", character="", chapter="", unlock=""):
    name = clean(name)
    if not name: return
    ITEMS.append(dict(category=cat, name=name, location=location.strip(),
                      details=details.strip(), character=character.strip(),
                      chapter=chapter.strip(), unlock=unlock.strip(), source=source))

def numbered(path, cat, source, loc_re=None):
    """Položky vo forme '#N – ...' v <p>, so stopkou na nadpis regiónu."""
    cur = ""
    for tag, tx in blocks(path):
        if tag in ("h2", "h3"):
            m = re.match(r'^(Mariana|Leonard|Kelly|Lummox|Vice-Dale|Vice City)(?:\s*\((\d+).*)?$', tx)
            cur = m.group(1) if m else tx
            continue
        m = re.match(r'^#\d+\s*[–—:-]\s*(.+)$', tx)
        if m:
            body = m.group(1)
            if loc_re:
                lm = re.search(loc_re, body)
                if lm:
                    loc = lm.group(1).strip()
                    rest = (body[:lm.start()] + " " + body[lm.end():]).strip(" –—:-.")
                    add(cat, rest or body, source, location=loc, details=body)
                    continue
            parts = re.split(r'\s[–—-]\s', body, maxsplit=1)
            if len(parts) == 2:
                add(cat, parts[1].strip() or parts[0].strip(), source,
                    location=cur or parts[0].strip(), details=body)
            else:
                add(cat, body, source, location=cur, details=body)

PP = "https://www.powerpyx.com"

# ---------- číselné kategórie z raw/ ----------
numbered(f"{RAW}/flamingos.html", "collectibles", f"{PP}/gta-6-all-cocaine-flamingo-locations/")
numbered(f"{RAW}/magazines.html", "collectibles", f"{PP}/gta-6-all-magazines-books-comics-locations/")
numbered(f"{RAW}/stuntjumps.html", "stunts", f"{PP}/gta-6-all-stunt-jump-locations/")
numbered(f"{RAW}/basejumps.html", "stunts", f"{PP}/gta-6-all-base-jump-locations/")
numbered(f"{RAW}/golf.html", "activities", f"{PP}/gta-6-all-golf-course-locations/")
numbered(f"{RAW}/pool.html", "activities", f"{PP}/gta-6-all-pool-opponent-locations/",
         loc_re=r'((?:Mariana|Vice-Dale|Leonard|Kelly|Lummox|Vice City)[^–—]+)$')

# bookswaps + knife flights + underwater + basketball: vlastné patterny
for tag, tx in blocks(f"{RAW}/bookswap.html"):
    m = re.search(r'Book Swap #\d+ – (.+?)(?:\s*–\s*(.+))?$', tx)
    if m: add("collectibles", "Book Swap: " + m.group(1), f"{PP}/gta-6-all-book-swap-locations/",
              location=m.group(2) or "", details=tx)
for tag, tx in blocks(f"{RAW}/knifeflights.html"):
    m = re.search(r'Knife Flight #\d+ – (.+?)(?:\s*\(.*\))?\s*:\s*$', tx)
    if m: add("stunts", m.group(1), f"{PP}/gta-6-all-knife-flight-locations/", location="Vice City")
cur = ""
for tag, tx in blocks(f"{RAW}/underwater.html"):
    if tag in ("h2","h3","h4"): cur = tx
    m = re.match(r'^Underwater Discovery #\d+:\s*(.+)$', tx)
    if m: add("collectibles", m.group(1), f"{PP}/gta-6-all-underwater-discoveries-locations/",
              location=cur, details=tx)
cur = ""
for tag, tx in blocks(f"{RAW}/basketball.html"):
    if tag in ("h2","h3","h4") and ("County" in tx or "Vice" in tx): cur = tx
    m = re.match(r'^Basketball Hoop #(\d+)\s+(.+)$', tx)
    if m: add("activities", f"Basketball Hoop #{m.group(1)}", f"{PP}/gta-6-all-basketball-hoop-locations/",
              location=cur, details=tx)

# ---------- WAiNK li zoznamy ----------
for fname, sub, label in [("waink_landmarks","31 Landmarks","Landmarks"),("waink_curiosities","35 Curiosities","Curiosities"),
                          ("waink_sculptures","23 Sculptures","Sculptures"),("waink_peewees","4 Peewees Billboards","Peewees Billboards"),
                          ("waink_noflusher","15 No Flusher Tags","No Flusher Tags")]:
    p = f"{RAW}/{fname}.html"
    if not os.path.exists(p): continue
    src = f"{PP}/gta-6-all-{ {'waink_landmarks':'landmark-scan-locations','waink_curiosities':'curiosities-scan-locations','waink_sculptures':'sculptures-scan-locations','waink_peewees':'peewees-billboard-locations','waink_noflusher':'no-flusher-tag-utility-markings-locations'}[fname] }/"
    for tag, tx in blocks(p):
        if tag == "li" and len(tx) > 3 and "Guide" not in tx:
            parts = re.split(r'\s[–—-]\s', tx, maxsplit=1)
            if len(parts) == 2:
                add("collectibles", parts[0].strip(), src, location=parts[1].strip(), details=f"WAiNK {label}")
            else:
                add("collectibles", tx, src, details=f"WAiNK {label}")

# ---------- meditations: h3 konkrétne lokácie + p text ----------
med_src = f"{PP}/gta-6-all-meditation-spot-locations/"
for tag, tx in blocks(f"{RAW}/meditations.html"):
    if tag.startswith("h") and "Meditation" in tx and len(tx) > 12:
        add("collectibles", tx, med_src, details="Meditation spot – 15 of 18 stačí na 100 % (2× na postavu)")

# ---------- challenges: h3 skupiny + p položky "#N – Názov – popis" ----------
chl_src = f"{PP}/gta-6-all-challenges-guide/"
cur = ""
for tag, tx in blocks(f"{RAW}/challenges.html"):
    if tag.startswith("h"):
        m = re.match(r'^(.+?)\s*\(\d+ Challenges\)$', tx)
        cur = m.group(1) if m else tx
        continue
    m = re.match(r'^.+? #\d+ – ([^–—]+?)\s*[–—-]\s*(.+)$', tx)
    if m: add("activities", m.group(1).strip(), chl_src, location=cur, details=m.group(2).strip())

# ---------- Bret's hunts: h3/h4 položky ----------
bre_src = f"{PP}/gta-6-all-brets-target-decks-locations-brets-hunts/"
for tag, tx in blocks(f"{RAW}/brets.html"):
    if "Target Deck #" in tx:
        add("activities", tx, bre_src, character="Jason", details="Bret's hunts – karnsy včasné/pristine; len Jason solo")

# ---------- race challenges: p "#N Názov / popis" ----------
rc_src = f"{PP}/gta-6-all-race-challenge-locations-gold-medals/"
for tag, tx in blocks(f"{RAW}/racechallenges.html"):
    m = re.match(r'^#(\d+)\s+(.+)$', tx)
    if m and len(m.group(2)) > 6 and "loc" not in m.group(2)[:6].lower():
        add("races", m.group(2).strip(), rc_src, details=tx[:300])

# ---------- unique races: h3 skupiny + počty ----------
ur_src = f"{PP}/gta-6-all-unique-race-locations-racing-activities/"
for tag, tx in blocks(f"{RAW}/uniqueraces.html"):
    if tag == "h3":
        m = re.search(r'\((\d+)\s+(Races?|Unique Races?)\)', tx)
        n = int(m.group(1)) if m else 1
        base = re.sub(r'\s*\(\d+\s+(Races?|Unique Races?)\)\s*$', '', tx).strip()
        for i in range(1, n+1):
            add("races", f"{base} – Race {i}", ur_src)
    elif tag == "h2":
        m = re.search(r'\((\d+)\s+Unique Races\)', tx)
        if m:
            base = re.sub(r'^Races \d+-\d+\s*[–—-]\s*', '', tx)
            base = re.sub(r'\s*\(\d+\s+Unique Races\)\s*$', '', base).strip()
            # h3 podskupiny pridajú detaily; h2 bez h3 → generické riadky
            pass

# ---------- drone races: h2 lokácie + li par časy ----------
dr_src = f"{PP}/gta-6-all-top-fun-drone-race-time-trial-locations/"
locs, par = [], {}
for tag, tx in blocks(f"{RAW}/droneraces.html"):
    m = re.match(r'^Top Fun Drones #\d+ – (.+)$', tx)
    if m: locs.append(m.group(1).strip())
    m = re.match(r'^(.+?) Par Time: (.+)$', tx)
    if m: par[m.group(1).strip()] = m.group(2).strip()
for loc in locs:
    extra = ""
    for k, v in par.items():
        if k.split()[0].lower() in loc.lower() or loc.split()[0].lower() in k.lower():
            extra = f"Par Time {v}"; break
    add("races", f"Drone Race – {loc}", dr_src, location=loc, details=extra)

# ---------- shooting ranges: h2 + li obtiažnosti ----------
sr_src = f"{PP}/gta-6-all-shooting-range-gold-medal-challenges/"
levels = []
for tag, tx in blocks(f"{RAW}/shootingranges.html"):
    if tag == "li" and tx in ("Beginner","Intermediate","Advanced","Master"):
        levels.append(tx)
ranges = [tx for tag, tx in blocks(f"{RAW}/shootingranges.html") if tag == "h2"]
for r in ranges:
    add("activities", r, sr_src, details="Shooting range – Gold medailu získaš za všetky obtiažnosti (Beginner/Intermediate/Advanced/Master)")

# ---------- playlists: h3 ----------
for tag, tx in blocks(f"{RAW}/playlists.html"):
    if tag.startswith("h") and len(tx) > 4 and "Overview" not in tx:
        add("collectibles", tx, f"{PP}/gta-6-all-unique-playlist-collectible-locations/", details="Unique Playlist – WAiNK scan posteru")

# ---------- videogames: h2 ----------
for tag, tx in blocks(f"{RAW}/videogames.html"):
    if tag == "h2":
        m = re.match(r'^#\d+\s*[–—-]\s*(.+)$', tx)
        if m: add("activities", m.group(1), f"{PP}/gta-6-all-video-game-locations/", location="doma – JoySystem konzola")

# ---------- styles: "#N – Názov" (Jason/Lucia/tattoos/watches) ----------
for fname, char in [("styles_jason","Jason"),("styles_lucia","Lucia"),("styles_tattoos",""),("styles_watches","")]:
    p = f"{RAW}/{fname}.html"
    if not os.path.exists(p): continue
    src = f"{PP}/gta-6-all-{fname.replace('_','-')}-locations/"
    cur = ""
    for tag, tx in blocks(p):
        if tag.startswith("h"): cur = tx if "County" in tx else cur
        m = re.match(r'^#\d+\s*[–—-]\s*(.+)$', tx)
        if m: add("collectibles", m.group(1).split(" – ")[0].strip() or m.group(1), src,
                  location=cur, character=char, details=tx[:400])

# ---------- kenton: h2 sety + náleziská v p ----------
ke_src = f"{PP}/gta-6-all-kenton-sets-locations-search-the-dive-sites/"
for tag, tx in blocks(f"{RAW}/kenton.html"):
    if tag == "h2":
        m = re.match(r'^#\d+\s*[–—-]\s*(.+)$', tx)
        if m: add("collectibles", m.group(1), ke_src, character="Jason", details="Kenton Set / potápačské nálezisko (Kenton Rees)")

# ---------- crime: gang ops, bank jobs, payday, smash'n'grabs, stickups ----------
crime_src = lambda slug: f"{PP}/{slug}/"
for path, slug in [(f"{DATA_RAW}/pp-gang-ops.html","gta-6-all-illegal-gang-operations-locations"),
                   (f"{DATA_RAW}/pp-gta-6-all-bank-jobs-locations-bank-vaults.html","gta-6-all-bank-jobs-locations-bank-vaults"),
                   (f"{DATA_RAW}/pp-gta-6-all-payday-loans-jobs-locations.html","gta-6-all-payday-loans-jobs-locations"),
                   (f"{DATA_RAW}/pp-gta-6-all-smash-n-grabs-locations.html","gta-6-all-smash-n-grabs-locations")]:
    if os.path.exists(path):
        numbered(path, "crime", crime_src(slug))
if os.path.exists(f"{RAW}/stickups.html"):
    cur = ""
    for tag, tx in blocks(f"{RAW}/stickups.html"):
        if tag == "h2": cur = tx
        elif tag == "li" and len(tx) > 3 and "Stick" not in tx:
            add("crime", tx, crime_src("gta-6-all-convenience-stores-locations"),
                location=cur, details="Stick-up / convenience store – okradni (91 stick-ups v hre, 50 stačí na 100 %); zdroj má 72 obchodov")

# ---------- 35 completion riadkov z pp-100-checklist.html ----------
t = open(f"{DATA_RAW}/pp-100-checklist.html", encoding='utf-8', errors='replace').read()
m = re.search(r'class="entry-content[^"]*"', t)
s = t[m.start():] if m else t
i = s.find("GTA VI 100% Completion Checklist")
seg35 = s[i:s.find("GTA VI 100% Completion Guide", i)] if i > 0 else ""
cur = ""
for mm in re.finditer(r'<p><strong>(.*?)</strong></p>|<li>(.*?)</li>', seg35, re.S):
    if mm.group(1):
        cur = clean(mm.group(1))
    else:
        txt = clean(mm.group(2))
        if txt:
            href = re.search(r'href="([^"]+)"', mm.group(2))
            add("completion", txt, href.group(1) if href else f"{PP}/gta-6-100-completion-checklist-guide/",
                location=cur)

# ---------- vozidlá: li zoznamy podľa typov ----------
veh_map = {
 "pp-veh-coupes":("Coupes","gta-6-all-vehicles-coupes"), "pp-veh-muscle":("Muscle","gta-6-all-vehicles-muscle-cars"),
 "pp-veh-sports":("Sports","gta-6-all-vehicles-sports-cars"), "pp-veh-super":("Super","gta-6-all-vehicles-super-cars"),
 "pp-veh-suvs":("SUVs","gta-6-all-vehicles-suvs"), "pp-veh-sedans":("Sedans","gta-6-all-vehicles-sedans"),
 "pp-veh-pickups":("Pickups","gta-6-all-vehicles-pickups"), "pp-veh-vans":("Vans","gta-6-all-vehicles-vans"),
 "pp-veh-offroad":("Off-road","gta-6-all-vehicles-off-road"), "pp-veh-bikes":("Bikes","gta-6-all-vehicles-bikes-motorcycles"),
 "pp-veh-aircraft":("Aircraft","gta-6-all-vehicles-aircraft"), "pp-veh-trucks":("Trucks","gta-6-all-vehicles-trucks"),
 "pp-veh-utility":("Utility","gta-6-all-vehicles-utility"), "pp-veh-emergency":("Emergency","gta-6-all-vehicles-emergency"),
 "pp-veh-military":("Military","gta-6-all-vehicles-military"), "pp-veh-industrial":("Industrial","gta-6-all-vehicles-industrial"),
 "pp-veh-transport":("Transport","gta-6-all-vehicles-transport"),
}
for key, (label, slug) in veh_map.items():
    p = f"{DATA_RAW}/{key}.html"
    if not os.path.exists(p): continue
    for tag, tx in blocks(p):
        if tag == "li" and len(tx) > 3 and "Overview" not in tx and "Total" not in tx and "Guide" not in tx and "Types" not in tx:
            add("vehicles", tx, f"{PP}/{slug}/", location=label,
                details="WAiNK scan / jazda – Progress > Vehicles")

# ---------- zvieratá ----------
an_map = {"pp-an-mammals":("Mammals",18),"pp-an-birds":("Birds",None),"pp-an-fish":("Fish",None),
          "pp-an-reptiles":("Reptiles",None),"pp-an-aquatic":("Aquatic",None),"pp-an-hunting":("Hunting",None),
          "pp-an-catsdogs":("Cats & Dogs",None),"pp-an-other":("Other",None)}
for key, (label, _) in an_map.items():
    p = f"{DATA_RAW}/{key}.html"
    if not os.path.exists(p): continue
    for tag, tx in blocks(p):
        if tag == "li" and len(tx) > 3 and "Overview" not in tx and "Total" not in tx and "Guide" not in tx and "Types" not in tx:
            add("animals", tx, f"{PP}/gta-6-all-animals-{label.lower().replace(' & ','-').replace(' ','-')}/",
                location=label, details="Študuj ďalekohľadom (zoom + hold) – Progress > Animals")

# ---------- zbrane: sekcie h2 + li ----------
wp = f"{DATA_RAW}/pp-gta-6-all-weapons.html"
if os.path.exists(wp):
    curw = ""
    for tag, tx in blocks(wp):
        if tag == "h2":
            curw = re.sub(r'\s*\(\d+ Total\)\s*$', '', tx).strip()
        elif tag == "li" and len(tx) > 2 and "Variants" not in tx:
            if curw.startswith("Variants"):
                continue  # 130 variantov vynecháme — len riadok completion ich počíta
            add("weapons", tx, f"{PP}/gta-6-all-weapons/", location=curw,
                details="Kúpiš v Ammu-Nation / nájdeš vo svete – 50 z 66 stačí na 100 %")

# ---------- MapGenie karty (480) ----------
mg = "/tmp/mg_cards.html"
if os.path.exists(mg):
    s = open(mg, encoding='utf-8', errors='replace').read()
    for mm in re.finditer(r'<tr[^>]*>(.*?)</tr>', s, re.S):
        row = mm.group(1)
        tds = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
        if len(tds) < 3: continue
        name = clean(tds[1])
        loc = clean(tds[2])
        lm = re.search(r'^Location:\s*(.+)$', loc)
        if lm: loc = lm.group(1).strip()
        if name and loc:
            add("collectibles", name, "https://mapgenie.io/grand-theft-auto-6/guides/collectible-cards",
                location=loc, details="Collectible Card (MapGenie)")

# ---------- easter eggy: gtabase 274 + progressbar-only ----------
eg_src = "https://www.gtabase.com/gta-6/map/?feature=easter-eggs"
try:
    gt = json.load(open(f"{DATA}/_tmp_gtabase_eg.json", encoding='utf-8'))
    for row in gt:
        if len(row) >= 4:
            add("easter-eggs", row[1], eg_src, location=row[2], details=row[3])
except Exception as e:
    print("gtabase eggs fail:", e)
try:
    pb = json.load(open(f"{DATA}/_tmp_pb_eg.json", encoding='utf-8'))
    seen = {i["name"].lower() for i in ITEMS if i["category"] == "easter-eggs"}
    for row in pb:
        if len(row) >= 2 and row[0].lower() not in seen:
            add("easter-eggs", row[0], "https://progressbar.gg/gta6/easter-eggs/", details=row[1])
except Exception as e:
    print("progressbar eggs fail:", e)

# ---------- safes z tracker.md ----------
tk = open(f"{CACHE}/tracker.gg-5c28fb6850.md", encoding='utf-8', errors='replace').read()
section = ""
cur_h = ""
buf = []
def flush():
    global cur_h, buf
    if cur_h:
        desc = " ".join(x.strip() for x in buf if x.strip() and not x.strip().startswith("!") and "Show on map" not in x and "details" not in x[:30])
        desc = re.sub(r'\[Show on map\]\(.*?\)', '', desc)
        desc = re.sub(r'\s+', ' ', desc).strip()
        if "Safe Code:" in cur_h:
            name, code = cur_h.split("Safe Code:", 1)
            name = name.strip(); code = code.strip().strip('`')
            if code == "Changes every time":
                add("safes", name, "https://tracker.gg/gta6/safe-codes",
                    details=f"Kód sa mení pri každom save/loade – hľadaj ho na mieste. {desc}"[:500])
            else:
                add("safes", name, "https://tracker.gg/gta6/safe-codes",
                    details=f"Kód {code} – {desc}"[:500])
        elif section == "Garage and keypad codes" and " Code:" in cur_h:
            name, code = cur_h.split(" Code:", 1)
            name = name.strip(); code = code.strip().strip('`')
            if code == "Changes every time":
                add("safes", name, "https://tracker.gg/gta6/safe-codes",
                    details=f"Klávesnicový kód sa mení – {desc}"[:500])
            else:
                add("safes", name, "https://tracker.gg/gta6/safe-codes",
                    details=f"Kód {code} – {desc}"[:500])
        elif section == "No code required":
            name = cur_h.split(":")[0].strip()
            add("safes", name, "https://tracker.gg/gta6/safe-codes",
                details=f"Bez kódu – {desc}"[:500])
    cur_h, buf = "", []
for line in tk.splitlines():
    if line.startswith("## "):
        flush(); section = line[3:].strip()
    elif line.startswith("### "):
        flush(); cur_h = line[4:].strip()
    elif cur_h and line.strip():
        buf.append(line.strip())
flush()

# ---------- príbeh: misie z walkthrough cache ----------
wt = open(f"{CACHE}/www.powerpyx.com-7c0910a346.md", encoding='utf-8', errors='replace').read()
chap = ""
for line in wt.splitlines():
    m = re.match(r'^## (.+)$', line)
    if m and "Strangers" not in m.group(1):
        chap = m.group(1).strip(); continue
    if re.match(r'^## Strangers', line): break
    m = re.match(r'^\d+\.\s+\[(.+?)\]\((.+?)\)', line)
    if m:
        name, url = m.group(1), m.group(2)
        is_opt = name.startswith("Optional")
        add("side" if is_opt else "story", name, url, chapter=chap,
            details="Voliteľná misia" if is_opt else "Hlavná misia (príbeh)")

# ---------- Strangers & Freaks z walkthroughu ----------
mode = None; giver = ""; chap = ""
for line in wt.splitlines():
    if line.startswith("## Strangers"): mode = "sf"; continue
    if mode != "sf": continue
    m = re.match(r'^\*\*(Chapter .+?):\*\*', line)
    if m: chap = m.group(1).strip(); continue
    m = re.match(r'^([A-Z][A-Za-z\'\- ]+?)(?:\s*\(|\s*–|\s*:)', line)
    if m and not line.startswith(("1","2","3","4","5","6","7","8","9")) and len(line) < 120 and ("counts for" in line or "doesn’t count" in line or "Secret" in line):
        giver = m.group(1).strip()
    m = re.match(r'^\d+\.\s+\[(.+?)\]\((.+?)\)', line)
    if m:
        add("strangers", m.group(1), m.group(2), chapter=chap,
            details=("Od: " + giver) if giver else "", unlock=chap)
    if line.startswith("**Secret Missions"):
        giver = "Secret / easter egg questline"; chap = "Secret"

# ---------- stat boosty z GTABase cache ----------
sb = open(f"{CACHE}/www.gtabase.com-6129f23bc7.md", encoding='utf-8', errors='replace').read()
sblines = sb.splitlines()
for idx, line in enumerate(sblines):
    mm = re.match(r'^## (.+)$', line)
    if mm and "Stamina" in mm.group(1) or (mm and "Health" in mm.group(1)) or (mm and "Focus" in mm.group(1)):
        nxt = ""
        for j in range(idx+1, min(idx+8, len(sblines))):
            t2 = sblines[j].strip()
            if t2 and not t2.startswith("#") and not t2.startswith("!"):
                nxt = t2; break
        add("stat-boosts", mm.group(1).strip(),
            "https://www.gtabase.com/gta-6/articles/all-permanent-stat-boost-missions-in-gta-6",
            details=nxt[:400])

# fix: id + dedupe
seen = {}
out = []
for it in ITEMS:
    base = re.sub(r'[^a-z0-9]+', '-', (it["category"] + "-" + it["name"]).lower()).strip('-')[:100] or it["category"]
    iid = base
    if iid in seen:
        seen[iid] += 1; iid = f"{base}-{seen[iid]}"
    else:
        seen[iid] = 1
    it2 = dict(it); it2["id"] = iid; out.append(it2)

os.makedirs(DATA, exist_ok=True)
with open(f"{DATA}/items.json", "w", encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

from collections import Counter
c = Counter(i["category"] for i in out)
print(f"TOTAL {len(out)}")
for k in sorted(c): print(f"  {k}: {c[k]}")
print("safes s kódom:", sum(1 for i in out if i["category"]=="safes" and re.search(r'\d{3,}', i["details"])))
