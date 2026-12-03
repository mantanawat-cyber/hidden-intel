# Fact audit brief: card-intel hard mode

Thai guessing game: players draw hint cards and guess which character/animal it is from 6 choices. Decoy choices are picked from characters listed in each card's `fits`. An expert friend group plays, so a card that secretly identifies one character ("leak") or a false statement ruins the round.

Input: `audit_in_<batch>.json` = {series: [{id, answer, cards:[8 × {type,label,text,fits}]}]}. Order: easy×3, medium×3, hard×2. `fits` = ids of OTHER characters in the same series (this file) for whom the card's statement is also true.

## Check every card
1. **Text true for the answer?** Canon-true (anime/manga; animals: biologically true). If false or doubtful, rewrite.
2. **Every id in `fits` really true?** Remove ids for which the statement is false. This matters most: a wrong fit makes an easy/medium card secretly identify the answer.
3. **Missing fits?** If the statement is clearly also true for another character in the file, add that id (keeps decoys honest).
4. **Leaks in easy/medium:** names of people/groups/places/techniques/items pointing to one character, catchphrases, signature looks/items, or wording that only one character fits even if `fits` claims otherwise.
5. **Hard** may be identifying, but no answer name and must be true.
6. Labels must not give the answer away.

## Constraints after your fixes
- easy: fits ≥ 2 other ids; medium: fits ≥ 1. If removing wrong fits drops below, rewrite the card to a genuinely shared trait.
- Across all 8 cards the answer must be the only one for whom all cards are true (intersection of fits is empty).
- Thai, ≤ 90 chars, natural phrasing. Keep `answer` and type order unchanged.
- Use your own knowledge; use WebSearch (load via ToolSearch "select:WebSearch") when unsure. Never invent facts. If a fact can't be verified, replace it with one you can verify.

## Output
- `audit_out_<batch>.json`: same structure as input, every id present, all 8 cards (unchanged ones copied as-is).
- `audit_log_<batch>.md`: one line per change: `id#cardIndex: what was wrong → fix`.
- Validate: `WORK_DIR=<WORK_DIR> python3 -I <repo>/tools/audit_check.py <batch>` until it prints PASS.
- Do not edit project files. Final report under 120 words: checker line, number of changes by kind (false text / wrong fit / missing fit / leak), and the 3 most serious problems found.
