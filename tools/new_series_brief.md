# Brief: add a new anime series to card-intel (Thai card guessing game)

Players draw hint cards and guess the character from 6 choices. Look at existing data for style: `/Users/man/tests/card-intel/questions.json` (normal mode) and `/Users/man/tests/card-intel/questions-hard.json` (hard mode, e.g. the "Naruto" or "Demon Slayer" entries). Do not edit those files.

## Normal mode — 3 characters (the most famous ones)
Same format and tone as questions.json: `{id, answer, anime, group:"อนิเมะ", cards:[10]}`, cards = easy×3, medium×3, hard×2, spy×2 with `{type,label,text}` (no fits). Names/techniques may appear in cards here (like existing entries), but never the answer's own name. Spy cards are copied exactly from existing entries:
`{"type":"spy","label":"👀","text":"แอบดูการ์ดในมือเพื่อน 1 ใบ โดยที่เพื่อนไม่รู้"}` ×2.

## Hard mode — 10 characters
Same format as questions-hard.json: cards = easy×3, medium×3, hard×2 each with `fits`, then the 2 spy cards. `fits` = ids of OTHER characters among your 10 for whom the statement is also true.
- easy: true for the answer AND ≥2 (aim 3+) others. Personality, role, position, school year, broad situation.
- medium: true for the answer AND ≥1 (aim 2) others. Narrower but still shared.
- hard: can identify (specific canon detail), still no names of the answer.
- Across all 8 info cards the answer must be the only one for whom all are true.
- No names of characters/teams/schools/techniques/catchphrases/signature looks in easy/medium. No answer name anywhere.
- Thai, ≤ 90 chars, natural phrasing. Answer format: `"ไทย (English)"`, e.g. `"กาอาระ (Gaara)"`.
- Pick 10 well-known characters that make good decoys for each other (mix of teams fine).

## Facts
Canon-true only (anime + manga). Use your knowledge; WebSearch (ToolSearch "select:WebSearch") to verify anything you are not sure about (heights, birthdays, positions, school years, family). Be strict about every id in `fits`.

## Output (the WORK_DIR given in your prompt)
- `new_normal_<key>.json`: list of 3 normal questions.
- `new_hard_<key>.json`: list of 10 hard questions.
- Validate hard: `python3 -I <repo>/tools/hard_check.py <path to new_hard_<key>.json>` until 0 errors (it checks order, fits rules, uniqueness, name leaks, length).
Final report under 100 words: checker line, the 10 hard + 3 normal character names.
