#!/usr/bin/env python3
"""Step 3. Build or rebuild Board.md (Day 1, Day 2, ...) and Rejected.md from Segments.md.

Usage:  python3 build_board.py <folder with Segments.md> [--seed N]

Length rule: a verse in any translation must be at most 350 characters (spaces and punctuation
counted, line breaks counted as one space). The Pali source may be longer. Verses whose repo
translations are over 350 get a warning line on the board, to be shortened when translating.

Rules for the order:
  1. The same theme never appears again within 4 days (at least 5 days apart).
  2. As far as possible every day of a week (7 days) has a different theme.
  3. Verses with nearly the same wording are kept at least 14 days apart.

Rebuild (when Board.md already exists):
  - a day with a line starting  > ✔   (approved / used) stays on its day
  - a day with a line starting  > ✘   (rejected) is cut, added to Rejected.md, and removed
  - every other verse is reshuffled into the remaining days
"""
import re, os, sys, random, collections

folder = sys.argv[1]
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 1
SEG, BOARD, REJ = (os.path.join(folder, f) for f in ("Segments.md", "Board.md", "Rejected.md"))

LIMIT = 350
NAMES = {"dhp": "Dhammapada", "ud": "Udāna", "iti": "Itivuttaka", "snp": "Sutta Nipāta"}

def display(uid):
    """dhp271–272 -> 'Dhammapada 271–272' (copy-ready citation used in headings)."""
    m = re.match(r"([a-z]+)(.*)", uid)
    return f"{NAMES.get(m.group(1), m.group(1))} {m.group(2)}" if m else uid

def uid_from_heading(rest):
    """'Dhammapada 271–272 · Theme' or 'dhp271–272 · Theme' -> 'dhp271–272'."""
    for pre, name in NAMES.items():
        if rest.startswith(name + " "):
            return pre + rest[len(name) + 1:].split(" ")[0]
    return rest.split(" ")[0]

HEAD = re.compile(r"## Day (\d+) · (.+)")

def section_lengths(body):
    out = {}
    for m in re.finditer(r"^\*\*(Pali|English|Vietnamese)\*\*[^\n]*\n(.*?)(?=\n\*\*|\Z)", body, re.S | re.M):
        out[m.group(1)] = len(re.sub(r"\s+", " ", m.group(2)).strip())
    return out

def length_note(body):
    L = section_lengths(body)
    over = {k: v for k, v in L.items() if k != "Pali" and v > LIMIT}
    if not over:
        return None
    note = "> ⚠ over 350 characters: " + ", ".join(f"{k} {v}" for k, v in over.items())
    if L.get("Pali", 0) > LIMIT:
        note += f" (Pali {L['Pali']}, kept as the source)"
    return note + ". Shorten the translations when preparing this verse."

# ---------- read Segments.md ----------
units = {}          # id -> dict(theme, body, en)
order = []
for blk in open(SEG, encoding="utf-8").read().split("\n## ")[1:]:
    uid = blk.split("\n")[0].strip()
    body = blk.split("\n", 1)[1].rsplit("\n---", 1)[0].strip("\n")
    theme = (re.search(r"^\*\*Theme:\*\*[ \t]*(.*)$", body, re.M).group(1).strip())
    en = re.search(r"\*\*English\*\*[^\n]*\n(.*?)(?:\n\*\*Vietnamese|\Z)", body, re.S)
    units[uid] = {"id": uid, "theme": theme or "(no theme)", "body": body,
                  "words": set(re.findall(r"[a-zāīūṅñṭḍṇḷṃ’']+", (en.group(1) if en else "").lower()))}
    order.append(uid)

# ---------- read existing Board.md ----------
fixed, rejected = {}, []          # position -> id ; ids
if os.path.exists(BOARD):
    for blk in re.split(r"\n(?=## Day \d+ )", open(BOARD, encoding="utf-8").read())[1:]:
        m = HEAD.match(blk)
        uid = uid_from_heading(m.group(2)) if m else None
        if not m or uid not in units:
            continue
        day = int(m.group(1))
        if re.search(r"^>\s*✘", blk, re.M):
            rejected.append(uid)
        elif re.search(r"^>\s*✔", blk, re.M):
            fixed[day] = uid
already_rej = set()
if os.path.exists(REJ):
    already_rej = set(re.findall(r"^## (\S+)", open(REJ, encoding="utf-8").read(), re.M))
rejected_all = already_rej | set(rejected)

# ---------- note: marks that were written on the day blocks ----------
marks = {}
if os.path.exists(BOARD):
    for blk in re.split(r"\n(?=## Day \d+ )", open(BOARD, encoding="utf-8").read())[1:]:
        m = HEAD.match(blk)
        if m:
            ml = [l for l in blk.split("\n") if re.match(r">\s*[✔✘]", l)]
            if ml:
                marks[uid_from_heading(m.group(2))] = ml

# ---------- scheduling ----------
pool = [u for u in order if u not in rejected_all and u not in set(fixed.values())]
total = len(pool) + len(fixed)
total = max(total, max(fixed, default=0))
similar = collections.defaultdict(set)
ids = [u for u in order if u not in rejected_all]
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        wa, wb = units[a]["words"], units[b]["words"]
        if wa and wb and len(wa & wb) / len(wa | wb) >= 0.6:
            similar[a].add(b); similar[b].add(a)

def attempt(rng):
    slot = {p: u for p, u in fixed.items()}
    left = collections.defaultdict(list)
    for u in pool:
        left[units[u]["theme"]].append(u)
    for t in left:
        rng.shuffle(left[t])
    viol = collections.Counter()
    def pos_of(u):
        return next((p for p, x in slot.items() if x == u), None)
    for p in range(1, total + 1):
        if p in slot:
            continue
        week = (p - 1) // 7
        near = {units[slot[q]]["theme"]: q for q in range(max(1, p - 4), min(total, p + 4) + 1) if q in slot}
        weekthemes = {units[slot[q]]["theme"] for q in range(week * 7 + 1, week * 7 + 8) if q in slot}
        simpos = [q for q in range(max(1, p - 13), p + 14) if q in slot]
        def level(t, u):
            v = 0
            if t in near: v += 100
            if t in weekthemes: v += 10
            if any(slot[q] in similar[u] for q in simpos): v += 1
            return v
        best = None
        for t, us in left.items():
            if not us:
                continue
            u = us[-1]
            lv = level(t, u)
            key = (lv, -len(us), rng.random())
            if best is None or key < best[0]:
                best = (key, t, u)
        if best is None:
            break
        lv, t, u = best[0][0], best[1], best[2]
        left[t].pop(); slot[p] = u
        if lv >= 100: viol["same theme within 4 days"] += 1
        elif lv >= 10: viol["theme repeats in the same week"] += 1
        elif lv >= 1: viol["similar wording within 14 days"] += 1
    score = (viol["same theme within 4 days"], viol["theme repeats in the same week"], viol["similar wording within 14 days"])
    return score, slot, viol

rng0 = random.Random(seed)
best = None
for i in range(60):
    sc, slot, viol = attempt(random.Random(rng0.random()))
    if best is None or sc < best[0]:
        best = (sc, slot, viol)
score, slot, viol = best

# ---------- write Board.md ----------
def short(t): return t
out = ["---", "title: Dhammapada board", "---", "", "# Dhammapada: verse of the day board", "",
       "Mark a day you approve by adding a line under its heading:  `> ✔ approved`  (it then stays on that day).",
       "Mark a day you reject with:  `> ✘ rejected`  (next rebuild moves it to Rejected.md and reshuffles the rest).", ""]
for p in sorted(slot):
    if (p - 1) % 7 == 0:
        out += [f"# Week {(p - 1) // 7 + 1}", ""]
    u = units[slot[p]]
    out += [f"## Day {p} · {display(u['id'])} · {u['theme']}", ""]
    out += marks.get(u["id"], [])
    if u["id"] in marks:
        out += [""]
    note = length_note(u["body"])
    if note:
        out += [note, ""]
    out += [u["body"], "", "---", ""]
open(BOARD, "w", encoding="utf-8").write("\n".join(out))

# ---------- write Rejected.md ----------
if rejected_all:
    old = open(REJ, encoding="utf-8").read() if os.path.exists(REJ) else \
        "---\ntitle: Dhammapada rejected verses\n---\n\n# Rejected verses (kept for future use)\n\n"
    for uid in rejected:
        if uid not in already_rej:
            old += f"\n## {uid}\n\n{units[uid]['body']}\n\n---\n"
    open(REJ, "w", encoding="utf-8").write(old)

print(f"{len(slot)} days, {len(fixed)} approved kept in place, {len(rejected)} newly rejected")
print("rule breaks:", dict(viol) or "none")
