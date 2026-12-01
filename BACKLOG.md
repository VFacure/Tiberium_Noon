# Backlog: Tiberium Noon

Work waiting to be picked up. Each item says where the evidence is.

## Open

- **KW: check formation ghosts by shader, not by vertex format.** The KW validator (`KW/tools/validate_c109.py`, check C) passes
  with 0 body models as ghosts, but it reads source meshes and treats a mesh without tangents as a preview. In TW the stock
  preview meshes carry tangents too, and 8 mod aircraft `_FP` meshes plus the Support Crawler `_FP`s turned out to be body copies
  drawn with the unit shader (`Objects*.fx`), which only a shader check over the compiled stream finds. Port
  `TW/tools/validate_ghost_models.py` to the KW stream and game definition and fix any unit it finds the same way
  (`TW/docs/FORMATION_GHOSTS.md`).
- **Owner play-test of TW 1.0.1 before the release**: `TW/docs/TESTING.md` items 19-21 (campaign free crawlers, formation ghosts).
  The release files for 1.0.1 are in `TW/build/release/` (`TW/RELEASE_FILES.md`); they replace the 1.0 set.
