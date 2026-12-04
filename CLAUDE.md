# card-intel (Hidden Intel)

Thai browser card game: players draw hint cards and guess a character/animal from 6 choices. Solo or multiplayer (Firebase RTDB). Deployed from this repo (`render.yaml`), GitHub `hidden-intel`.

## Files
- `index.html` — whole game (inline CSS/JS, Kanit font). Skins are `html[data-skin="..."]` CSS blocks (arcana = default, shonen, shojo); picker is `.skin-picker`, `setSkin()`, localStorage `ci-skin`.
- `questions.json` — **normal mode**. Don't change existing entries unless asked. Ids 1–40.
- `questions-hard.json` — **hard mode**, 322 questions, 10 characters per series (animals 20 per category). Groups: อนิเมะ, สัตว์, หนังไทย (Thai films; category "หนัง GDH", 10 films, ids 1501–1510, answer = film title), ซีรีส์ไทย (Thai TV dramas; answer = series title, categories "ละครช่อง 3" (10 series, 2569) "ละครช่อง 3 ย้อนหลัง" (11 older series, 2534–2559) and "ละครช่อง 7" (11 series: 6 from 2569 + 5 from 2546–2552)).
- `tools/` — `hard_check.py` (structural check of hard data), `smoke.js` (Playwright smoke test), `final_merge.py` (merge audit results / new series JSON into the datasets), `audit_check.py` (validate one audit batch), `audit_brief.md` + `new_series_brief.md` (prompts for parallel agents that fact-audit data / write a new series). Set `WORK_DIR` to the scratch folder holding the agents' output files.
- `images/` — untracked, leave alone.

## Question format
`{id, answer:"ไทย (English)", anime:<category>, group:"อนิเมะ"|"สัตว์", cards:[...]}`
Cards in order: easy×3, medium×3, hard×2, spy×2. Info card = `{type,label,text,fits}`; spy card is the fixed "แอบดูการ์ดในมือเพื่อน 1 ใบ โดยที่เพื่อนไม่รู้". Normal mode has no `fits`.
`fits` = ids of OTHER same-series characters for whom the card is also true; the game picks decoy choices from them. Categories come from the JSON automatically, so a new series needs no code change.

## Hard-mode rules (the point of the mode)
- easy: fits ≥ 2 others, medium: fits ≥ 1, so no easy/medium card identifies the answer alone. Hard cards may identify.
- Across all 8 info cards, the answer is the only one for whom all are true.
- No answer name in any card. Thai, ≤ 90 chars. No names/catchphrases/signature looks in easy/medium.
- Every fit must be canon-true. Wrong fits and invented hard-card details were the main problems found in audits. Verify with WebSearch when unsure; never invent.
- Id ranges used (hard): 101–137, 201–220, 301–320, 401–420, 501–520, 601–620, 701–715, 801–815, 901–993, 1001–1010 (Kuroko), 1101–1110 (Haikyu). 1201–1210 (Thai Channel 3 dramas 2569), 1301–1311 (Channel 3 older dramas), 1401–1411 (Channel 7 dramas), 1501–1510 (GDH films). Next free: 1601+. Normal next free: 41.

## Data accuracy caveat
- Hard-mode data was fact-audited (5 parallel agents) and Kuroko/Haikyu were added, but most facts came from the agents' own knowledge. Web verification was only partial (Haikyu: only Hinata's and Kuroo's birthdays; Kuroko: none). Not every card is source-verified.
- If friends report a weird card, fix it by id and re-run `tools/hard_check.py`.
- Audit/new-series output files live in a temp scratchpad that can be wiped; to reuse `final_merge.py`, have agents regenerate them in a fresh `WORK_DIR`.

## Thai series group (ซีรีส์ไทย)
- Hard mode only. Group wording lives in `GROUP_TEXT` in index.html (play title + answer prompt); decoys stay inside the same group.
- Facts came from agent web research (Sanook/Thairath pages) with source URLs; the user's Gemini JSON had almost no usable detail. Translator is excluded: not aired, no synopsis (the 10th series is ปิ่นอนงค์ instead). The older-drama list from Gemini had wrong channels/years for several titles (แจ๋วใจร้ายฯ = Ch7, รักนี้หัวใจเราจอง = not Ch3, หยาดน้ำค้าง not found, เจ้าสาวปริศนา only a weak source) — only agent-verified ones were used; สี่แผ่นดิน uses the Ch3 2534 version, ดาวหลงฟ้า the Ch3 2559 remake. Every card must be true of that specific version. Channel 7HD and "hot series" lists (10 titles each) are not added yet.
- Channel 7 notes: Gemini's list had wrong titles/years (รักร้ายสายลับ = 2566, แผนรักฉบับร้าย started Dec 2568, หน่วยรบภารกิจรัก not found, เพลงรักผาปืนแตก is a 2569 rerun of a 2557 drama); 2543–2545 Channel 7 dramas were dropped for lack of verifiable plot data. Reserve candidates not yet researched: แหวนรักข้ามเวลา, หลวงพ่อเสือ, เล่ห์ร้ายเกมลวง. Avoid time-sensitive cards (also streaming availability like Netflix) ("still airing"); use start period (first/second half of 2569), weekdays, genre. Series still airing at the time (ตะวันลวง, สองหัวใจ, เก็บแผ่นดิน): no ending spoilers.

## Thai films group (หนังไทย)
- Hard mode only; wording in `GROUP_TEXT` ("ทายชื่อหนังไทย"). GDH film list came from Gemini and held up on years (all 10 verified as GDH 559 releases), but its card file was unusable (id clash, failed hard_check, studio name used as a card although all films share it) — only the title list was used. Do not use studio/producer as a card in a single-studio category. Conflicting numbers between pages (runtime, gross) are never used in cards.

## Themes
Three skins: 🔮 arcana (default), 💥 shonen, 🌸 shojo. The shojo multiplayer lobby/play screens are untested.

## Game rules in code
Points `ptsFor(drawn)`: 1 card = 3, 2–3 = 2, more = 1. Wrong answer −1 (not below 0). Choices are seeded per question (roomId / soloSeed) so they don't change between draws. Deck is tiered easy→medium→hard, spies inserted after the first card.

## Check before finishing data work
```
python3 -I tools/hard_check.py          # must print "errors: 0"
node tools/smoke.js <series-substring>  # needs @playwright/test; set PLAYWRIGHT_PATH if not at ../Automate_FlashBulk
```
Playwright tips: `waitUntil:'load'` (networkidle hangs on Firebase), force-click `.deck-pile`.

## Working agreements
- Commit/push only when the user says so ("push เลย"). Commit message in Thai `feat:`/`fix:` style.
- Reply to the user in Thai.
