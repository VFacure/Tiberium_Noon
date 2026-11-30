# KW: campaign free crawlers, and the formation ghosts

2026-11-30, the KW maintainer. Nothing was played: the owner tests in game. Tools: `tools/author_c109.py` (the change),
`tools/kw_provider_keep.py` (a campaign patch step), and `tools/validate_c109.py` (a pipeline step, `reports/c109-validation.json`).

## 1. The free-crawler powers disabled in campaign

**Owner's report.** In campaign missions, usually right after the first objective, every unused free-crawler power
became disabled for good.

**How the powers work.** Each human player in a campaign mission gets a provider object
(`FSC_FreeCrawlerProvider<family>`), placed by `patch_kw_campaigns.py` in the player's default team. It holds the three
`OCLSpecialPower` free crawlers (the Scrin one holds the free Mobile Portals). Picking one creates a token that grants
`Upgrade_FSC_FreeCrawlerChosen` and `Upgrade_FSC_FreeCrawlerRetire`, which disable and retire the others. That part is as
designed.

**What else could disable them.** Every shipped campaign script (13 missions and the tutorial) was read. No native script
and no mod controller names the free powers. No script gives or removes the free-choice upgrades, and none deletes, kills
or sells a human's providers. Two defects remain:

- **The campaign AI block.** The powers also forbade `Upgrade_FR_CampaignAIBlocked`. That is the player upgrade that
  keeps the campaign AI from fielding crawlers: a helper in each AI player's default team grants it. Unlike every other
  free-choice upgrade, it was not `DO_NOT_TRANSFER`. Any route by which the human player came to hold that upgrade
  disabled every unused free crawler at once, for the rest of the mission. At least one mission (Temple Prime) hands an AI
  player's default team (`teamPlyrNOD_D`, with its blocker) to the player.
- **The provider handed away.** Temple Prime's "Transfer Control of Player to PlyrNod_D" gives the player's whole
  default team, which holds the providers, to an AI player. Only the AI's own team ever comes back.

**What was not found.** A single action that every mission runs at its first objective. The data shows nothing else
that can disable these powers. What is fixed removes every dependency except the pick, so the owner's live test will say
whether anything outside the data remains.

**The fix.**

- The six free crawlers and the free Mobile Portals forbid only `Upgrade_FSC_FreeCrawlerChosen`. The AI's own crawler
  powers keep their block. `Upgrade_FR_CampaignAIBlocked` is now `DO_NOT_TRANSFER`. The legacy generator
  `tools/author_crawler_ai.py` agrees, so a re-run cannot restore the old rule.
- After any transfer of a human's default team to another player, the patcher hands each of that human's providers
  straight back with `NAMED_TRANSFER_OWNERSHIP_PLAYER`, as the stock script already does one line later for its radar
  supplier.

## 2. The formation ghost: a red sheet and no model

**Owner's report.** The Wolf Tank's formation-move ghost showed a huge red sheet on the ground and no model, and other
units did too.

**Cause.** The Wolf's ghost mesh (`FSC_Wolf_FormationPreview`) is its body mesh, not a preview mesh. It carries the
body's bump-map vertex data (Tangents, Binormals) and body texture coordinates (-0.66 to 1.97). Every stock preview
mesh, and the mod's working previews, has no tangent frame and keeps both UV sets within 0..1. Drawn with the preview
shader and house-colour recolouring, it is a large flat house-coloured shape with no recognisable model.

**The same cause elsewhere** (the validator scans every unit the build compiles). These units' ghosts were mod body
models, or for the Colossus and the EP1 Stealth Tank body-derived `_FP` containers:

| Unit (and ranks) | Old ghost | New ghost (already in the build) |
|---|---|---|
| Wolf | `FSC_Wolf_FormationPreview` | `GUPREDTANK_FP_FS` (Predator) |
| Rhino, Veteran, Heroic, Elite | `FSC_GUL_VEHICLEAG_SKN` | `GUPREDTANK_FP_FS` |
| Thunderhead, Veteran, Heroic, Elite | `FSC_GUL_VEHICLEJ_SKN` | `GUPREDTANK_FP_FS` |
| Paladin | `FSC_GUPREDTANK2_SKN` | `GUPREDTANK_FP_FS` |
| Hunter Tank | `FSC_GUVEHICLEV_SKN` | `GUPREDTANK_FP_FS` |
| Juggernaut (EP1) | `FSC_GUL_VEHICLEG_SKN` | `GUBEHEMOTH_FP` (stock Juggernaut) |
| Colossus | `FSC_GUTITAN_FP` | `GUTITAN_FP` (stock Titan) |
| Mammoth (EP1) | `FSC_GUL_VEHICLED_SKN` | `GUMAMM_FP_FS` (Mammoth) |
| Arcus | `FSC_GUX_AIRCRAFTS_SKN` | `GUORCA_FP_FS` (Orca) |
| GDI Defensive and Offensive Crawler | `FSC_GUX_CRAWLERA/B_SKN` | `FSC_GUX_CRAWLERC_FP` (GDI Support Crawler) |
| Nod Defensive and Offensive Crawler | `FSC_NUX_CRAWLERA/B_SKN` | `FSC_NUX_CRAWLERC_FP` (Nod Support Crawler) |
| Stealth Tank (EP1) | `FSC_Fix069_NUM_VEHICLEE_FP` | `NUSTLTHTNK_FP` (stock Stealth Tank) |
| Centurion | `FSC_NUVEHICLEV_SKN` | `NUMECH_FP_FS` (Avatar) |
| Montauk | `FSC_NUMONTAUK_SKN` | `NURADR_FP_FS` (Raider) |

The light and medium GDI tanks without a stock counterpart (the Wolf, Rhino, Thunderhead, Paladin and Hunter Tank) show
the Predator's ghost: the right size, not their exact silhouette. A preview mesh made for each from its own model would
need new art, which this item does not make.

## The validator (`tools/validate_c109.py`)

- **A, source.** The free powers depend on nothing but the pick. Only the retire token (and, for the AI, its own crawler
  variants) grants the pick upgrades, and the AI block is `DO_NOT_TRANSFER`.
- **B, every shipped campaign map.** No script action hides, disables or grants away the free powers or their
  upgrades, or removes a human's providers. Every human player has its providers. Every transfer of a human's default team
  is followed by the providers' return.
- **C, every unit.** Each formation-ghost model held in the source is in preview format, and any other model is a stock
  preview, never a body model.
