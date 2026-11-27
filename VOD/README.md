# VOD: Verse of the Day (Pali Canon vault)

Part 1: Setup. Your own copy of SuttaCentral's `bilara-data`, kept in Obsidian and saved to GitHub.

**Source:** https://github.com/suttacentral/bilara-data (Pali root texts + translations in many languages)
**Rule:** never edit the source files. All of my own work goes in the `VOD` folder.

---

## How it is arranged

| Place | What it is |
|---|---|
| `suttacentral/bilara-data` | The original. Read-only for me. |
| `YOUR_USERNAME/bilara-data` (`origin`) | My fork on GitHub. |
| `published` branch | Exact copy of the source. I never commit here. |
| `my-work` branch | Where all my work is saved. |
| `upstream` | Link back to the original, push disabled. |
| `VOD/` | My own folder: `Week 1.md`, `Week 2.md`, ... (7 verses each). |

Folder on my PC: `C:\Users\gyats\Obsidian\Pali-Canon`

---

## Setup steps (done once)

**Step 1. Fork on GitHub**
1. Open https://github.com/suttacentral/bilara-data and log in.
2. Click **Fork**, then **Create fork**.

**Step 2. Open a terminal in the Obsidian folder**
1. Open the `Obsidian` folder in File Explorer.
2. Click the address bar, type `cmd`, press Enter.
3. Check git works: `git --version`

**Step 3. Download my copy (clone)**
1. On my fork page click **Code**, copy the HTTPS address.
2. Run:
   ```
   git clone --branch published --single-branch https://github.com/YOUR_USERNAME/bilara-data.git Pali-Canon
   ```

**Step 4. Protect the original and make my working branch**
```
cd Pali-Canon
git remote add upstream https://github.com/suttacentral/bilara-data.git
git remote set-url --push upstream DISABLED
git checkout -b my-work
```

**Step 5. Look at what was downloaded**
```
dir
dir translation
```
The `translation` folder has one folder per language (35 languages).

**Step 6. Open in Obsidian**
1. Obsidian, then vault icon (bottom-left), then **Open folder as vault**.
2. Choose `C:\Users\gyats\Obsidian\Pali-Canon`.
3. Click **Trust author and enable plugins** if asked.

**Step 7. Make my own folder**
1. New folder named `VOD`.
2. Inside it, a note named `Week 1`.

**Step 8. Save to GitHub**
```
git add VOD
git commit -m "Add VOD folder with Week 1"
git push -u origin my-work
```
Sign in to GitHub if a browser window opens.

**Step 9. Check on GitHub**
Open my fork, switch the branch dropdown to `my-work`, and confirm `VOD` is there.

---

## Everyday routine

Save new work (terminal inside `Pali-Canon`):
```
git add VOD
git commit -m "Week 2 verses"
git push
```

Get SuttaCentral's updates later (this does not touch `VOD`):
```
git fetch upstream
git merge upstream/published
```

---

## Where the data is

- Pali text: `root/pli/ms/`
- Translations: `translation/<language>/<translator>/`
- Each line has an ID like `dhp183`, the same in Pali and every translation. Always write this ID next to a verse so it can be traced back.
- Licences can differ by translator and language. Check before reusing a translation. Bhikkhu Sujato's English is CC0.

---

# Part 2: The Dhammapada board

Where things live:

| File | What it is |
|---|---|
| `VOD/Dhammapada/Segments.md` | Every Dhammapada verse spoken by the Buddha (409 units; a sentence that runs across verses is kept together, e.g. dhp87–88), with source details, a **Theme**, Pali, English and Vietnamese, copied exactly from the repo. |
| `VOD/Dhammapada/Board.md` | The same verses shuffled into Day 1, Day 2 ... in weeks of 7. No theme repeats within 4 days, and each week has 7 different themes. |
| `VOD/Dhammapada/Rejected.md` | Verses I cut, kept for future use. |
| `VOD/Week 1.md`, `Week 2.md` ... | The 10 verses translated at a time for a week (I need 7; the extra 3 cover rejections). |
| `VOD/_tools/` | Small scripts that build the files above and check lengths. Ask Claude to run them; no need to open them. |

How I use the board:
1. **Approve** a day: add a line `> ✔ approved` under its `## Day N` heading. It stays on that day for good.
2. **Reject** a day: add `> ✘ rejected` under its heading.
3. Ask Claude to **rebuild the board**. Rejected days move to `Rejected.md`; approved days stay; everything else is reshuffled.
4. Ask Claude to **translate the next 10 verses**. It writes `Week N.md` with Pali, English, Thai, Burmese, Hindi, Nepali, Vietnamese.
5. Save to GitHub: `Ctrl+P` → **Git: Commit all changes**, then **Git: Push**.

Languages and sources:
- Pali, English (Bhikkhu Sujato) and Vietnamese (Thích Minh Châu) come straight from the repo; all SuttaCentral translations are CC0.
- Thai, Burmese, Hindi and Nepali are Claude's drafts from the Pali, with the English as reference. They are labelled as drafts and should be checked by a fluent reader before use.

Length rule: a verse in any translation is at most **350 characters** (spaces and punctuation counted). The Pali may be longer when the verse needs it to feel complete. If a translation runs over by a few characters, Claude shortens it and keeps the meaning. A verse whose repo translations are over the limit gets a `> ⚠ over 350 characters` line on the board (only dhp137–140 does).

Letter style: in the Week notes, every line of the English and Vietnamese begins with a capital letter. `Segments.md` and `Board.md` keep the repo's text exactly as it is.

Adding another text later (Udāna, Itivuttaka ...): ask Claude to run the same stages with the new text.
