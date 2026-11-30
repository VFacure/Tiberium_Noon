# Backlog: Tiberium Noon (TW)

Work waiting to be distributed. The coordinator reads this when it distributes.

## After the owner's live test of 0.1.0

- Star publishes the first Tiberium Noon release with the TW files of `RELEASE_FILES.md` (the TW archive needs a
  split upload, it is over GitHub's 2 GiB asset limit).

## Balance pass (owner priority)

1. **Audit (done 2026-11-12, `_Balance/BALANCE_REPORT.md`)**: imported Resonance (`FSC_`) units against native
   Firestorm units.
2. **Agree** the target numbers with the owner from the report. Open questions are in `DECISIONS.md`.
3. **Apply** to the TW edition: patch the data stream (see `BUILDING.md`, authoring pipeline), rebuild, validate.
4. The KW edition applies the same balance in its own project.
5. The owner live-tests; anything the owner has not seen stays marked unverified.

## Now possible with one archive

- Campaign missions and base files (interface, art, maps) can be edited directly: a replacement added to the data
  build wins under the merge rule.
