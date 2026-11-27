#!/usr/bin/env python3
"""Build or rebuild Board.md (a short index: Day 1, Day 2, ...) and Rejected.md from Segments.md.

Usage:  python3 -I build_board.py <VOD/Text folder with Segments.md> [--seed N] [--today YYYY-MM-DD]

Where the user works: the Week notes (VOD/Week N.md, one level above the folder). In a day's block
there the user types, under the heading:
    > Approved                 the day stays where it is on the board
    > Rejected                 the block is cut from the Week note, added to Rejected.md, the rest reshuffled
    Published on DD/MM/YYYY    the day stays; once that date has passed the script adds  > Approved
Board.md is only an index kept by this script (one line per day with its status); do not edit it by hand.

Length rule: a translation must be at most 350 characters. Verses whose repo translations are over
350 get a flag in the index, to be shortened when translating.

Order rules:
  1. The same theme never appears again within 4 days (at least 5 days apart).
  2. As far as possible every day of a week (7 days) has a different theme.
  3. Verses with nearly the same wording are kept at least 14 days apart.
"""
import re, os, sys, glob, random, collections, datetime

folder = sys.argv[1].rstrip("/\\")
vod = os.path.dirname(os.path.abspath(folder))
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 1
TODAY = (datetime.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1])
         if "--today" in sys.argv else datetime.date.today())
SEG, BOARD, REJ = (os.path.join(folder, f) for f in ("Segments.md", "Board.md", "Rejected.md"))

LIMIT = 350
NAMES = {"dhp": "Dhammapada", "ud": "Udāna", "iti": "Itivuttaka", "snp": "Sutta Nipāta"}
APP_MARK = re.compile(r"^>\s*(approved|used|✔)\b", re.I | re.M)
REJ_MARK = re.compile(r"^>\s*(rejected|✘)\b", re.I | re.M)
PUB = re.compile(r"^Published on (\d{1,2})/(\d{1,2})/(\d{4})[ \t]*$", re.M)
HEAD = re.compile(r"## Day (\d+) · (.+)")

def parse_date(s):
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except ValueError:
        return None

def display(uid):
    m = re.match(r"([a-z]+)(.*)", uid)
    return f"{NAMES.get(m.group(1), m.group(1))} {m.group(2)}" if m else uid

def uid_from_heading(rest):
    for pre, name in NAMES.items():
        if rest.startswith(name + " "):
            return pre + rest[len(name) + 1:].split(" ")[0]
    return rest.split(" ")[0]

def section_lengths(body):
    out = {}
    for m in re.finditer(r"^\*\*(Pali|English|Vietnamese)\*\*[^\n]*\n(.*?)(?=\n\*\*|\Z)", body, re.S | re.M):
        out[m.group(1)] = len(re.sub(r"\s+", " ", m.group(2)).strip())
    return out

def over_limit(body):
    L = section_lengths(body)
    return {k: v for k, v in L.items() if k != "Pali" and v > LIMIT}

def read(p):
    return open(p, encoding="utf-8").read()

# ---------- Segments.md ----------
units, order = {}, []
for blk in read(SEG).split("\n## ")[1:]:
    uid = blk.split("\n")[0].strip()
    body = blk.split("\n", 1)[1].rsplit("\n---", 1)[0].strip("\n")
    theme = re.search(r"^\*\*Theme:\*\*[ \t]*(.*)$", body, re.M).group(1).strip()
    en = re.search(r"\*\*English\*\*[^\n]*\n(.*?)(?:\n\*\*Vietnamese|\Z)", body, re.S)
    units[uid] = {"id": uid, "theme": theme or "(no theme)", "body": body,
                  "words": set(re.findall(r"[a-zāīūṅñṭḍṇḷṃ’']+", (en.group(1) if en else "").lower()))}
    order.append(uid)

# ---------- existing Board.md: day of each verse and saved status ----------
board_day, board_status = {}, {}          # uid -> day ; uid -> ("Approved"|"Published", date|None)
if os.path.exists(BOARD):
    for line in read(BOARD).split("\n"):
        m = re.match(r"(?:## |- )Day (\d+) · (.+)", line)
        if not m:
            continue
        uid = uid_from_heading(m.group(2))
        if uid not in units:
            continue
        board_day[uid] = int(m.group(1))
        if " · Approved" in m.group(2):
            board_status[uid] = ("Approved", None)
        elif re.search(r" · Published (\d{1,2}/\d{1,2}/\d{4})", m.group(2)):
            board_status[uid] = ("Published", parse_date(m.group(2)))

# ---------- Week notes: marks ----------
def wnum(p):
    return int(re.search(r"Week (\d+)", os.path.basename(p)).group(1))
week_files = sorted(glob.glob(os.path.join(vod, "Week *.md")), key=wnum)
weeks = {}                                 # path -> (header, [(uid, block)])
for p in week_files:
    parts = re.split(r"\n(?=## Day \d+ )", read(p))
    blocks = []
    for blk in parts[1:]:
        m = HEAD.match(blk)
        uid = uid_from_heading(m.group(2)) if m else None
        blocks.append((uid if uid in units else None, blk))
    weeks[p] = (parts[0], blocks)

fixed, rejected, rej_blocks, status = {}, [], {}, dict(board_status)
touched = set()
for p, (head, blocks) in weeks.items():
    keep = []
    for uid, blk in blocks:
        if uid is None:
            keep.append((uid, blk)); continue
        if REJ_MARK.search(blk):
            rejected.append(uid); rej_blocks[uid] = blk.rstrip("\n").rstrip("-").rstrip("\n"); touched.add(p)
            continue
        pm = PUB.search(blk)
        if pm:
            status[uid] = ("Published", parse_date(pm.group(0)))
        elif APP_MARK.search(blk):
            status[uid] = ("Approved", None)
        if uid in status and status[uid][0] == "Published" and status[uid][1] and status[uid][1] < TODAY:
            status[uid] = ("Approved", None)
            if not APP_MARK.search(blk):
                blk = re.sub(r"(^Published on [^\n]*\n)", r"\1> Approved\n", blk, count=1, flags=re.M)
                touched.add(p)
        keep.append((uid, blk))
    weeks[p] = (head, keep)

already_rej = set(re.findall(r"^## (?:Day \d+ · )?(\S+)", read(REJ), re.M)) if os.path.exists(REJ) else set()
rejected_all = already_rej | set(rejected)
for uid in list(status):
    if uid in rejected_all:
        del status[uid]
for uid in status:
    day = board_day.get(uid)
    if day:
        fixed[day] = uid
translated = {}                            # uid -> week number
for p, (head, blocks) in weeks.items():
    for uid, _ in blocks:
        if uid:
            translated[uid] = wnum(p)

# ---------- scheduling ----------
pool = [u for u in order if u not in rejected_all and u not in set(fixed.values())]
total = max(len(pool) + len(fixed), max(fixed, default=0))
similar = collections.defaultdict(set)
ids = [u for u in order if u not in rejected_all]
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        wa, wb = units[a]["words"], units[b]["words"]
        if wa and wb and len(wa & wb) / len(wa | wb) >= 0.6:
            similar[a].add(b); similar[b].add(a)

def attempt(rng):
    slot = dict(fixed)
    left = collections.defaultdict(list)
    for u in pool:
        left[units[u]["theme"]].append(u)
    for t in left:
        rng.shuffle(left[t])
    viol = collections.Counter()
    for p in range(1, total + 1):
        if p in slot:
            continue
        week = (p - 1) // 7
        near = {units[slot[q]]["theme"] for q in range(max(1, p - 4), min(total, p + 4) + 1) if q in slot}
        weekthemes = {units[slot[q]]["theme"] for q in range(week * 7 + 1, week * 7 + 8) if q in slot}
        simpos = [q for q in range(max(1, p - 13), p + 14) if q in slot]
        best = None
        for t, us in left.items():
            if not us:
                continue
            u = us[-1]
            lv = (100 if t in near else 0) + (10 if t in weekthemes else 0) + \
                 (1 if any(slot[q] in similar[u] for q in simpos) else 0)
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
    return (viol["same theme within 4 days"], viol["theme repeats in the same week"],
            viol["similar wording within 14 days"]), slot, viol

rng0 = random.Random(seed)
best = None
for _ in range(60):
    sc, slot, viol = attempt(random.Random(rng0.random()))
    if best is None or sc < best[0]:
        best = (sc, slot, viol)
score, slot, viol = best

# ---------- write Board.md (index only) ----------
out = ["---", "title: Dhammapada board", "---", "", "# Dhammapada: verse of the day board", "",
       "This is an index kept by the script. Do not edit it. Approve or reject verses in the Week notes:",
       "type `> Approved` or `> Rejected` under a day's heading, or `Published on DD/MM/YYYY` "
       "(it becomes Approved once that date has passed). Then ask Claude to rebuild the board.", ""]
for p in sorted(slot):
    if (p - 1) % 7 == 0:
        out += [f"# Week {(p - 1) // 7 + 1}", ""]
    u = units[slot[p]]
    toks = [f"Day {p}", display(u["id"]), u["theme"]]
    st = status.get(u["id"])
    if st:
        toks.append("Approved" if st[0] == "Approved" else "Published " + st[1].strftime("%d/%m/%Y"))
    if u["id"] in translated:
        toks.append(f"in Week {translated[u['id']]}")
    ov = over_limit(u["body"])
    if ov:
        toks.append("⚠ over 350: " + ", ".join(f"{k} {v}" for k, v in ov.items()) + " (shorten when translating)")
    out.append("- " + " · ".join(toks))
    if p % 7 == 0:
        out.append("")
open(BOARD, "w", encoding="utf-8").write("\n".join(out) + "\n")

# ---------- Rejected.md ----------
if rejected_all:
    old = read(REJ) if os.path.exists(REJ) else \
        "---\ntitle: Dhammapada rejected verses\n---\n\n# Rejected verses (kept for future use)\n\n"
    for uid in rejected:
        if uid not in already_rej:
            blk = rej_blocks[uid]
            blk = re.sub(r"^## Day \d+ · ", "## ", blk)
            blk = re.sub(r"^>\s*(rejected|✘)[^\n]*\n?", "", blk, flags=re.I | re.M)
            old += "\n" + blk.rstrip() + "\n\n---\n"
    open(REJ, "w", encoding="utf-8").write(old)

# ---------- write Week notes back (only those changed) ----------
for p in touched:
    head, blocks = weeks[p]
    open(p, "w", encoding="utf-8").write("\n".join([head] + [b for _, b in blocks]))

print(f"{len(slot)} days, {len(fixed)} approved/published kept in place, {len(rejected)} newly rejected")
for p, (head, blocks) in weeks.items():
    n = sum(1 for u, _ in blocks if u)
    r = sum(1 for u in rejected if True)
    print(f"{os.path.basename(p)}: {n} candidates left")
if len(rejected) > 3:
    print(f"more than 3 rejected: translate {len(rejected)} replacement verses and append them to the Week note")
print("rule breaks:", dict(viol) or "none")
