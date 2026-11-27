#!/usr/bin/env python3
"""Step 1. Extract Dhammapada verses from a bilara-data checkout into Segments.md.

Usage:  python3 extract_verses.py <bilara-data folder> <output folder>

- Pali (root/pli/ms), English (Sujato) and Vietnamese (Thich Minh Chau) are copied exactly
  (only the editorial markup tags <j> and <em> are removed).
- A sentence that runs across several verse numbers is kept together as one unit (e.g. dhp87–88).
- If Segments.md already exists, the **Theme:** values you or Claude set are kept.
"""
import json, re, sys, glob, os

repo, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
SEG = os.path.join(out, "Segments.md")

# verse numbers that must stay together because the sentence continues (found by script: no full stop at the end)
# plus pairs where the second verse only makes sense with the first ("that" refers back)
EXTRA_JOIN = {(249, 250), (262, 263)}

def load(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except FileNotFoundError:
        return {}

def clean(s):
    s = re.sub(r"</?(j|em)>", "", s)
    return re.sub(r"\s{2,}", " ", s).strip()

verses = {}
for rootfile in sorted(glob.glob(os.path.join(repo, "root/pli/ms/sutta/kn/dhp/*_root-pli-ms.json"))):
    uid = os.path.basename(rootfile).split("_")[0]
    root = load(rootfile)
    en = load(os.path.join(repo, f"translation/en/sujato/sutta/kn/dhp/{uid}_translation-en-sujato.json"))
    vi = load(os.path.join(repo, f"translation/vi/phantuananh/sutta/kn/dhp/{uid}_translation-vi-phantuananh.json"))
    k03 = next((k for k in root if k.endswith(":0.3")), "")
    vagga, en_vagga = root.get(k03, "").strip(), en.get(k03, "").strip()
    for k in root:
        m = re.fullmatch(r"dhp(\d+):(\d+)", k)
        if not m:
            continue
        n, line = int(m.group(1)), int(m.group(2))
        if line == 0 or not en.get(k, "").strip():
            continue   # story title (:0) and end-of-chapter colophons have no English: not verse lines
        v = verses.setdefault(n, {"n": n, "file": uid, "vagga": vagga, "en_vagga": en_vagga,
                                  "pali": [], "en": [], "vi": [], "occasion": ""})
        v["pali"].append((line, clean(root[k])))
        for code, d in (("en", en), ("vi", vi)):
            if d.get(k, "").strip():
                v[code].append((line, clean(d[k])))
    for k in root:
        m = re.fullmatch(r"dhp(\d+):0(?:\.4)?", k)
        if m and int(m.group(1)) in verses and root[k].strip():
            verses[int(m.group(1))]["occasion"] = clean(root[k])

def text(v, code):
    return "\n".join(t for _, t in sorted(v[code]))

bad = [n for n, v in verses.items() if len(v["pali"]) != len(v["en"]) or (v["vi"] and len(v["vi"]) != len(v["pali"]))]
print("verses whose Pali / English / Vietnamese line counts differ:", bad)

# group into units
units, cur = [], []
for n in sorted(verses):
    cur.append(n)
    last_en = text(verses[n], "en")
    ends_sentence = bool(re.search(r"[.?!”’\")]\s*$", last_en))
    if ends_sentence and (n, n + 1) not in EXTRA_JOIN:
        units.append(cur); cur = []
if cur:
    units.append(cur)

# keep existing themes
themes = {}
if os.path.exists(SEG):
    for blk in open(SEG, encoding="utf-8").read().split("\n## ")[1:]:
        uid = blk.split("\n")[0].strip()
        m = re.search(r"^\*\*Theme:\*\*[ \t]*(.*)$", blk, re.M)
        if m and m.group(1).strip():
            themes[uid] = m.group(1).strip()

def uid_of(u):
    return f"dhp{u[0]}" if len(u) == 1 else f"dhp{u[0]}–{u[-1]}"

md = ["---", "title: Dhammapada segments",
      "source: SuttaCentral bilara-data (Pali Mahāsaṅgīti edition; English Bhikkhu Sujato; Vietnamese Thích Minh Châu), translations CC0",
      "---", "", "# Dhammapada: verses of the Buddha", "",
      "Copied exactly from bilara-data. Do not edit the Pali or the repo translations here.",
      "The Dhammapada is traditionally the Buddha's own verses, each spoken on an occasion told in the commentary.",
      "You may change any **Theme:** line by hand; the board uses what is written here.", ""]
for u in units:
    vs = [verses[n] for n in u]
    v0 = vs[0]
    uid = uid_of(u)
    url = f"https://suttacentral.net/{v0['file']}/en/sujato#dhp{u[0]}:1"
    occ = "; ".join(v["occasion"] for v in vs if v["occasion"])
    md += [f"## {uid}", "",
           f"**Source:** Khuddakanikāya › Dhammapada › {v0['en_vagga'] or v0['vagga']} ({v0['vagga']}) · [{uid}]({url})",
           "**Speaker:** The Buddha" + (f" · occasion: {occ}" if occ else ""),
           f"**Theme:** {themes.get(uid, '')}", "",
           "**Pali**", "\n\n".join(text(v, "pali") for v in vs), "",
           "**English** (Bhikkhu Sujato, CC0)", "\n\n".join(text(v, "en") for v in vs), ""]
    if all(v["vi"] for v in vs):
        md += ["**Vietnamese** (Thích Minh Châu, CC0)", "\n\n".join(text(v, "vi") for v in vs), ""]
    md += ["---", ""]
open(SEG, "w", encoding="utf-8").write("\n".join(md))
print(len(verses), "verses ->", len(units), "units")
print("multi-verse units:", [uid_of(u) for u in units if len(u) > 1])
