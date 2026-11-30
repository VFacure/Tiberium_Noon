# The KW skirmish AI never fields its crawlers (KW 0.1.3, `compile-noon-005`)

Owner's report, 2026-11-19: in Kane's Wrath the AI never builds the special crawlers, at any difficulty, while in TW it
does. Asked first: is the cause the uplink tech not arriving, or the AI not being coded for KW's crawlers?

## Answer

**Neither of the two named causes.** The uplink tech is not the problem: an AI crawler (`FR_AI_FSC_...`) grants its own
uplink and weapon upgrades the moment it appears (`ModuleTag_FR_AutoUplink`, `ModuleTag_FR_AutoWeapons`), and from then
on the AI builds the crawler's units like any factory's. The AI is also coded for KW's crawlers: the opening plans,
the dispatch helper and the AI crawler copies are all in the KW build, the same as TW.

**The AI never gets its first crawler at all**, and with no crawler there is nothing to build crawler units from. Every
route to that first crawler in the data hangs on one engine behaviour that does not show in KW:

| Route (all in `kw-generated/CrawlerAI.xml`) | Needs | Seen in KW noon-004 |
|---|---|---|
| Opening plan builds `FR_OpeningCrawlerDispatchGDI/NOD` (the "power plant" that spawns a crawler) | the AI yard's dispatch command set, swapped in by `CommandSetUpgrade` on the engine-granted `Upgrade_<Easy..Brutal>AI<Single|Multi>Player` | no crawler next to the AI's first plant |
| Role controller (`FR_AIController<F><Role>`, seeded by the yard 1-3 s in) replaces itself with the AI crawler | the same engine-granted difficulty upgrades (`ReplaceSelfUpgrade`); Brutal was not even listed | no crawler at the controller spot |
| "Safety net": `Upgrade_FR_AIChoice*` | something to grant it | nothing in the current data grants it (left over from an older design) |

The difficulty-upgrade grant is an engine routine (`cnc3ep1.dat` 0x5703C1, see `docs/DISPATCH_BUTTON_HIDE.md`) that
runs only when the AI player's controller has an enable byte set; in TW it fires, in KW it evidently does not for
skirmish AIs (both routes that depend on it failed together for a Hard GDI AI). TW's AI works with the identical data
because TW's engine grants the upgrade.

Evidence (live, noon-004, Crosstown Conflict, Hard GDI and Hard Nod AIs allied with me so their bases are visible):
`reports/live-c36/30-gdi-ai-opening-1..6.jpg`, the GDI AI's base every 8 s for the first minute: yard, power plant,
refinery, barracks, no crawler; `reports/live-c36/21..27-*`: both AI bases after ~8 minutes, full bases, no crawler.

## Fix

A third route that does not depend on the engine grant: each role controller now also carries an AI-only power,
`SpecialPower_FR_AIDeploy<F><Role>` (no prerequisite except "no crawler chosen yet" and "not campaign AI"), driven by
`AISpecialPowerUpdate` modules (`SPECIAL_POWER_BUILD_CONYARD`, the type EA uses for the AI deploying MCVs and packed
crawlers, plus `SPECIAL_POWER_REINFORCEMENT`). It fires the existing crawler OCL (`OCL_FR_AI<F><Role>Crawler`: the
choice token, so the choice is consumed exactly as before, and the deployed AI crawler). Only AI players run
`AISpecialPowerUpdate`; a human's controller never fires it and expires after 120 s as before. The first route to
succeed consumes the choice (`Upgrade_FSC_FreeCrawlerChosen`), which blocks the others, so an AI never gets two.

Also closed: Brutal is now in the controller's `ReplaceSelfUpgrade` triggers (pre-existing gap from earlier work).

Subfactions: the six subfaction yards (Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59) are
regenerated from the main yards and carry the same controller seed, so their AIs (personalities `<id>_<Subfaction>`
from earlier work) take the same route. Scrin keeps its route (controller `FR_AIControllerAlien` with the free mobile portals
power, same `AISpecialPowerUpdate` mechanism).

## Proof so far (compile-noon-005)

- `tools/validate_c36.py` (`reports/c36-validation.json`, noon-005 against noon-004): the six role controllers carry the
  AI-only deploy power, its two `AISpecialPowerUpdate` hooks and the Brutal triggers (`deploy` PASS); nothing outside
  The earlier list changed in the gameplay stream (`stream` PASS).
- `tools/validate_subfactions.py`: every subfaction Side carries the family's skirmish personalities and opening
  moves, and the crawler AI is in the stream (`ai` PASS).

## Live results

**PENDING LIVE TEST.** The owner needed the PC (Star's notice, 2026-11-19), so no game was launched for noon-005. To
check: a skirmish with Hard or Brutal AIs (GDI, Nod, Scrin and at least one subfaction, allied so their bases are
visible); within the first minutes each GDI/Nod AI should have a deployed crawler next to its base and then build
crawler units from it. If an AI still shows no crawler, the `AISpecialPowerUpdate` route did not fire either, and the
next step is to trace the engine's AI special-power scan for the controller object.

**TW and KW differ here** because the engines do: TW grants the difficulty upgrade, so the TW AI gets its crawler
through the opening plan and controller routes; KW evidently does not, so KW adds the third, AI-special-power route. The
data the two editions share (opening plans, controllers, AI crawler copies) is otherwise the same.
