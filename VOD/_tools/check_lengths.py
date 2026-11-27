#!/usr/bin/env python3
"""Check that every translation in a Week note (or Board/Segments file) is at most 350 characters.

Usage:  python3 check_lengths.py <file.md>

Each verse is a "## ..." block with bold language labels such as **English** or **Thai (Claude draft)**.
Characters are counted with spaces and punctuation; line breaks count as one space.
A one-line source name under the label (e.g. "Dhammapada 271–272") is not counted.
The Pali section is only reported, never flagged, because the source may be long.
"""
import re, sys
LIMIT = 350
text = open(sys.argv[1], encoding="utf-8").read()
bad = 0
for blk in text.split("\n## ")[1:]:
    head = blk.split("\n")[0].strip()
    for m in re.finditer(r"^\*\*([^*\n]+)\*\*[^\n]*\n(.*?)(?=\n\*\*|\n---|\Z)", blk, re.S | re.M):
        label = m.group(1).strip()
        if label.split()[0] in ("Source:", "Speaker:", "Theme:"):
            continue
        body = m.group(2).strip("\n")
        first, _, rest = body.partition("\n\n")
        # a one-line source name such as "Dhammapada 271–272" before the verse is not part of the verse
        if rest and "\n" not in first and len(first) <= 40 and re.search(r"[\d๐-๙၀-၉०-९]$", first):
            body = rest
        n = len(re.sub(r"\s+", " ", body).strip())
        if label.startswith("Pali"):
            if n > LIMIT:
                print(f"{head}: Pali {n} (source, allowed)")
        elif n > LIMIT:
            bad += 1
            print(f"{head}: {label} {n} characters, {n - LIMIT} over")
print("all translations within 350 characters" if not bad else f"{bad} translation(s) over 350")
sys.exit(1 if bad else 0)
