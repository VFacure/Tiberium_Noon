# Backlog (Kane's Wrath edition)

Work waiting to be distributed. Newest at the bottom.

- After the owner's live test of 0.1.1: act on `docs/SUBFACTION_RESTORE.md` findings (campaign subfaction AIs, Global
  Conquest placement, the five subfaction skirmish AIs not yet seen live, online lobby).
- Global Conquest: subfaction strike forces still use the stock subfaction `StrikeForceBuildTemplate` (native Side,
  stock subfaction units). If GC subfaction armies misbehave, give the subfaction Sides copies of the family templates,
  the same way `tools/author_subfaction_ai.py` does for skirmish AI.
- Mission-specific AI personalities of the stock campaign (`CM_*_AIP_*`) still prefer subfaction units. If the live test
  shows a campaign enemy that builds too little, re-author those personalities' unit preferences to the main roster
  (needs the stock AI states decompiled into owned XML first).
- Conform `KW/` to `_shared/STRUCTURE.md` (owner order 6) and move common tools to `_shared/`.

