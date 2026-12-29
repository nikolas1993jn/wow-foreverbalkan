import json, re, html, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

IZVORI = {
    "Wowhead": "https://www.wowhead.com/news/rss/all",
    "Icy Veins": "https://wp-prod.icy-veins.com/custom-rss/?category=wow",
    "Blizzard Watch": "https://blizzardwatch.com/feed",
    "Google News": "https://news.google.com/rss/search?q=%22WoW+Forever%22+OR+%22Warcraft+Forever%22+when:14d&hl=en-US&gl=US&ceid=US:en",
}
TEME = {
    "Raidovi": r"raid|boss|barrow|hyjal",
    "Dungeoni": r"dungeon",
    "Profesije": r"profession|craft|herb|mining|alchemy|enchant|gold farm",
    "Klase": r"class|druid|hunter|mage|paladin|priest|rogue|shaman|warlock|warrior|talent",
    "PvP": r"pvp|battleground|arena|honor|alterac",
}

vijesti, vidjeno = [], set()
for ime, url in IZVORI.items():
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ForeverBalkan)"})
        korijen = ET.fromstring(urllib.request.urlopen(req, timeout=30).read().strip())
    except Exception as e:
        print(f"{ime}: greska {e}")
        continue
    broj = 0
    for i in korijen.iter("item"):
        naslov = html.unescape((i.findtext("title") or "").strip())
        link = (i.findtext("link") or "").strip()
        kat = " ".join(c.text or "" for c in i.findall("category"))
        if "forever" not in f"{naslov} {link} {kat}".lower():
            continue
        izvor = i.findtext("source") or ime
        if ime == "Google News":
            if not re.search(r"wow|warcraft", naslov, re.I):
                continue
            naslov = naslov.removesuffix(f" - {izvor}")
        kljuc = re.sub(r"\W", "", naslov.lower())
        if not link.startswith("http") or kljuc in vidjeno:
            continue
        try:
            datum = parsedate_to_datetime(i.findtext("pubDate")).isoformat()
        except Exception:
            continue
        tema = next((t for t, r in TEME.items() if re.search(rf"\b({r})", naslov, re.I)), "Ostalo")
        vidjeno.add(kljuc)
        vijesti.append({"naslov": naslov, "link": link, "izvor": izvor, "datum": datum, "tema": tema})
        broj += 1
    print(f"{ime}: {broj}")

if not vijesti:
    raise SystemExit("Nema nijedne vijesti, stari sajt ostaje.")
vijesti.sort(key=lambda v: v["datum"], reverse=True)
with open("vijesti.json", "w", encoding="utf-8") as f:
    json.dump(vijesti[:80], f, ensure_ascii=False)
