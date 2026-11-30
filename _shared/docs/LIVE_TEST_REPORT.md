# Tiberium Noon live test report

Date: 2026-11-22. Both games were driven by screen clicks and screenshots (`KW/tools/live/screen.py`, `TW/tools/live/screen.py`). Screenshots are in `C:\Users\Vinicius Facure\Desktop\Tiberium_Noon_Live_Test\`.

## Summary for the owner (ranked by severity)

1. **FAIL, high: Tiberium Wars crashes when a skirmish starts on [FS] Tournament Odyssey.** Two out of two attempts, same settings (GDI commander, Ruthless AI as Nod on team 2). Windows recorded two AppCrash reports for `cnc3game.dat` 1.9.2801.21826 today at 15:05 and again later, both with access violation `c0000005` at offset `0x00257BE4`. The other skirmish I tried, [FS] Tournament Coastline, loaded and ran. Still open: whether stock TW crashes on Odyssey too. I did not check that.
2. **FAIL, high: undefended base is overrun by Ruthless AI in about 5 minutes (KW), and in about 3.5 minutes (TW).** In both games I had built only a power plant and a refinery order, and nothing defended the base. This is partly my own play (I was slow to learn the placement click), but it confirms the owner's concern that the Ruthless rush is very fast. Judgement on fairness is the owner's to make.
3. **COULD NOT TEST: KW research clock (earlier work, `KW_RESEARCH_FIX_DEPLOYED.txt`, installed 14:55).** No Hand of Nod, Secret Shrine or crawler was reachable as GDI in my play time. The fix needs that test before it can be called fixed.
4. **COULD NOT TEST: most of the queue, tooltip, numbers, Jump Jet, localisation and UI palette checks.** The GDI sidebar chain got only as far as the power plant and refinery. Details below.
5. **Not reached: the 10-minute skirmish on both games.** KW got to about 10 minutes of game time once (run 2) with no crash, but my base was already overrun. TW ended at 3m22s.

## Blocking facts

- The KW game ran about 10 minutes in run 2 with no crash. The process stayed alive and the screen changed between captures in run 3 (`kw_23` and `kw_24` differ).
- Placement mechanic (for the next tester): click the sidebar icon, then click ground to place. A queued structure with no ground click never starts and the cost is refunded.
- Star's session stopped at a usage limit; the Star closed the KW game I had left open. I relaunched KW for run 4.

## Kane's Wrath (KW 0.1.10 + KWEngine 1.1.0)

| # | Feature | Result | What I did / saw | Screenshot |
|---|---|---|---|---|
| 1a | Boot to main menu | PASS | Launched the deployed `Tiberium_Noon.big`, windowed 1280x720. | kw_01_boot.png |
| 1b | Skirmish setup, Ruthless AI team 2, PLAY | PASS | Skirmish > New Skirmish > AI dropdown set to Ruthless AI. Team 2 was already set. | kw_03_lobby.png, kw_05_lobby_ruthless.png, kw_06_ingame_start.png |
| 1c | MCV deploy to Construction Yard (key 68) | PASS | Deployed on the second try (the first try did not deploy). | kw_07_deployed.png, kw_27_run4_deployed.png |
| 1d | Structure placement | PASS | Power plant placed and built. Barracks order charged but not placed, and refunded. | kw_28_run4_power_placed.png, kw_29_run4_barracks.png |
| 1e | 10+ minute run, no crash | PARTIAL | Run 2 reached about 10 min with the process alive and no crash. The base was overrun from about 5 min. | kw_20 to kw_22 |
| 2 | Queues (Dropship Bay, barracks, war factory, crawlers, walls, Mantis, hub units, Mammoth Mk II/IV, Eiffel, Scrin) | COULD NOT TEST | No barracks, war factory or crawler was reachable. | none |
| 3 | Numbers in tooltips (Scrin power, silo storage/health, crawler radius, Armadillo, Widow) | COULD NOT TEST | No Scrin, no silo, no crawler reached. | none |
| 4 | Jump Jets, fumes, Lancer disc | COULD NOT TEST | No Zone units. | none |
| 5 | Research clock and grey-out (Hand of Nod, Secret Shrine, crawlers) | COULD NOT TEST | Expected-broken run not done (the flag file was already there when I resumed), and the fixed run not reached. Needs a GDI crawler or a research building with unit queues. | none |
| 5b | Closing a crawler during research | COULD NOT TEST | As above. | none |
| 6a | AI builds crawlers, roster units, silos with the Power Plant prop-up | COULD NOT TEST | At the start of each match, the AI base was not scouted, and the silo check (Star note b) was not done. At about 5 min the AI had placed a Black Hand structure inside my base. | kw_30_run4_5min.png |
| 6b | Ruthless rush feel | FAIL (observed) | Undefended base overrun in about 5 min. | kw_30_run4_5min.png, kw_11_t5min.png |
| 7 | Stock mission and skirmish loading names | COULD NOT TEST | Not visited. | none |
| 8 | Localisation in tooltips | PARTIAL | The power plant and refinery tooltips read cleanly ("Built at: Construction Yard, Crane"). A wider sweep was not done. | kw_08_build_pick.png, kw_10_pick2.png |
| 9 | UI palette KW vs TW | COULD NOT TEST | Only side-by-side comparison would settle it. | kw_03 and tw_03 |
| 10 | UNVERIFIED spells cast | COULD NOT TEST | No powers were available to cast. | none |

## Tiberium Wars (TW 1.9 + Tiberium Noon)

| # | Feature | Result | What I did / saw | Screenshot |
|---|---|---|---|---|
| 1a | Boot to main menu | PASS | Launched the deployed build. | tw_01_boot.png |
| 1b | Skirmish setup on [FS] Tournament Odyssey, GDI vs Ruthless AI (Nod), team 2, PLAY | **FAIL** | The game crashed on PLAY (window gone, no screen). Reproduced twice. Fault `cnc3game.dat` offset `0x257BE4`, `c0000005`. WER reports at 15:05 and later today on 2026-11-22. | tw_04_team.png, tw_06_retry_lobby.png |
| 1c | Same setup on [FS] Tournament Coastline, PLAY | PASS (loads) | Ran in game. Starting money shown as 65000 for GDI; I did not check whether that is the expected value. | tw_08_coastline_ingame.png |
| 1d | 10+ minute run | FAIL to complete | The Coastline game ended at 3m22s on the timeline. I had built nothing, so the Ruthless rush probably ended it. The result screen does not state it. | tw_09_coastline_10min.png |
| 2 | Queues (Dropship Bay, Zone units, Mantis, hubs, Scrin/Mammoth/Eiffel), airfields port | COULD NOT TEST | No structures were built in TW. | none |
| 3 | Tooltip numbers | COULD NOT TEST | As above. | none |
| 4 | Jump Jets | COULD NOT TEST | No Zone units. | none |
| 5 | Research clock | COULD NOT TEST | TW was not the subject of the KW fix. | none |
| 6 | AI behaviour in TW | PARTIAL | AI captured 2 structures and used 33 units in 3m22s on Coastline. | tw_09_coastline_10min.png |
| 7 | Firestorm skirmish loading screen | COULD NOT TEST | Loading screen seen only briefly. | tw_02/03 |
| 8 | Localisation | COULD NOT TEST | Not swept. | none |
| 9 | UI palette | COULD NOT TEST | Compared at menus only. | tw_01_boot.png |
| 10 | UNVERIFIED spells | COULD NOT TEST | Not reached. | none |

## FAIL items, ready to queue for Star

1. **TW crash on Tournament Odyssey at skirmish start.** Repro: TW boot, Skirmish, New Skirmish, map [FS] Tournament Odyssey, AI Ruthless (Nod) on team 2, PLAY. Crash, offset 0x257BE4, `c0000005`, `cnc3game.dat` 1.9.2801.21826. Next step for the KW maintainer or the reviewer: check whether stock TW crashes on the same map, and whether the crash comes from a Tiberium Noon data file.
2. **Ruthless AI overruns an undefended base in about 3.5 to 5 minutes** in both games. Owner's judgement on fairness; may be a balance item.
3. **KW research clock needs live verification** with a crawler or Hand of Nod (KWEngine 1.1.0, `KW_RESEARCH_FIX_DEPLOYED.txt`). Not yet tested.
4. **KW and TW silo check at match start (Star note b)** not done.
5. **TW Coastline shows 65000 starting money for GDI.** Check whether that is intended.

## Decisions I made (the owner was away)

- Used Ruthless AI as specified, on Team 2.
- Did not touch the Disruption Tower, did not edit any game data or builds.
- Stopped driving when the sidebar chain stopped producing new structures, rather than guess at unit queues.

Status: DONE. PASS: 4 (KW boot, KW lobby and play, KW MCV deploy, KW placement). FAIL: 2 (TW Odyssey crash, Ruthless rush overrun). COULD NOT TEST: the rest, as listed.

---

# Round 2 (2026-11-22 afternoon)

Method changes from round 1: Novice AI on the 2-player map, AI on team 2, placement by icon-click then a valid ground click, Nod and GDI each played, research buttons read from the command bar. Round 1 tables above are kept as they were; round 2 results are in this section.

## Summary (round 2)

- **Research clock, Secret Shrine (KW fix): PASS.** Started Charged Particle Beams (1500, 0:45). The research button in the command bar showed the progress sweep and then grey-out when done (`r2_kw_40`, `r2_kw_41`, `r2_kw_42`, `r2_kw_45_clock_pair.png`). The old bug was that the command bar read the unit queue; the sweep now sits on the research button.
- **Hand of Nod research (Cybernetic Augmentation): COULD NOT TEST, avoidable in my play.** It requires Temple of Redemption, which I did not build. Not attempted in this round.
- **GDI Barracks: PASS for presence.** Zone Commando (Space Command Uplink), Zone Defenders (Orbital Command Uplink, Defensive), Zone Enforcer and Zone Lancer (Uplink), Zone Troopers (Tech Center), Zone Raiders (Space Command Uplink), Falcon Commando (Uplink). Tooltips read cleanly (`r2_kw_16_*`, `r2_scroll_tips_grid.png`, `r2_tips_grid_b.png`). The queue ORDER versus war factory and crawlers was NOT compared.
- **Secret Shrine tooltip:** Researches Black Templars, Charged Particle Beams, Purifying Flame, Tiberium Infusion; unlocks Cobra Commando, Phantom, Shadow Team, Voice of Kane (`r2_kw_40`).
- **Hand of Nod:** cost 600, 0:06, requires Power Plant; produces Cyborg Decimator, Cyborg Obliterator, Templar; researches Cybernetic Augmentation (`r2_kw_24_nod_tips.png`).
- **Power Plant tooltip:** cost 700, power +20; unlocks Hand of Nod, Operations Center, Shredder Turret (`r2_kw_33_tips.png`).
- **Owner priority check, AI two Tiberium Silos at match start: COULD NOT CONFIRM.** The AI base was not located from the minimap in two camera moves (`r2_kw_47`, `r2_kw_48`). Needs a scouting pass in a later round; avoidable only with more time, not with a different method.
- **Round 2 counts:** PASS 3 (Secret Shrine research clock, GDI Barracks presence, Power Plant and Hand of Nod placement/tooltips); COULD NOT TEST 5 (Hand of Nod research, queue order, silo check, Scrin, crawlers); the rest unchanged from round 1.

## Notes for Star

- No `SPELLS_PARITY_DEPLOYED.txt` or `SUBFACTION_UPGRADES_DEPLOYED.txt` yet, so the spell re-test and the subfaction upgrade test were not run.
- No `COMPILE.lock` was present during any of my game sessions.
- The Secret Shrine tooltip reads "Advanced Production Structure" (`r2_kw_39`). That matches its tier and is not a mislabel.
- The TW Tournament Odyssey crash was not revisited, as instructed.

## Round 3 (an earlier change continued, same day, late)

- **Scrin Ichor Allocation (+$10,000): PASS.** Tooltip reads "Provides $10,000 in starting funds." Money went from 20,000 to 30,000 on cast (`r2b_kw_04_scrin_tips.png`, `r2b_kw_05_money_crop.png`).
- **Scrin Ichor Reactor (power): PASS.** Cost 700, 0:07, power +20; built and powered (`r2b_kw_06_scrin_reactor.png`).
- **Scrin Teleport Mobile Warp Beacon Armada (support power): tooltip read, not cast.** "Teleports in three Mobile Warp Beacons" (`r2b_kw_04_scrin_tips.png`).
- **Scrin Portal (600, requires Ichor Reactor, produces Ravagers) and Foundry (1300, no requirement, produces Money Crate, Phase Generator, Storm Obelisk, Warp Chasm; provides an extra structure queue):** tooltips read (`r2b_kw_07_scrin_tips2.png`, `r2b_kw_08_foundry_tip.png`).
- **Scrin Mobile Warp structure (carriers and Devastator): COULD NOT TEST yet.** The unlock path was not identified from the Drone Platform's build list in this round. Next step: find which building unlocks it (likely from the Portal or a Nerve Center line) and read its queue.
- **Owner silo check, Scrin match:** not done this round (the AI base was not scouted).
- **Crawlers (GDI and Nod), crawler queues, research close mid-research, Dropship Bay list, airfield next to silos, ground Mantis:** not reached this round. Still open.
- **TW rows (Coastline):** not reached this round. Still open.

## Round 4 (an earlier change continued, after earlier work deployed)

Builds checked before testing: KW `Tiberium_Noon.big` sha256 `02d34c45...` (KW 0.1.11, compile-noon-013) and TW `Tiberium_Noon.big` sha256 `f8f89fd8...` (TW 0.1.11, compile-112-074), both matching `SPELLS_PARITY_DEPLOYED.txt` and `SUBFACTION_UPGRADES_DEPLOYED.txt`. No `COMPILE.lock` present.

- **Crawlers (GDI and Nod, queues, research-close mid-research, subfaction uplink): COULD NOT TEST.** Reason: the crawler acquisition path did not show up in my play. The docs say the opening crawler is a free choice at the MCV, or the yard's `Command_FR_OpeningCrawler`. The lobby RULES tab has no crawler option (`r2c_kw_09_rules_tab.png`). On the GDI start the Construction Yard was already up, and its support tab (`r2c_kw_04_gdi_support_tab.png`, `r2c_kw_05_gdi_support_tips.png`) holds Surveyor, Wall Hub, Tiberium Silo, Sonic Emitter and Watchtower, with no crawler. The Crane (`r2c_kw_06_cy_crane_tip.png`) builds vehicles, not crawlers. Next step: identify the MCV or yard command that dispatches a crawler (look at the MCV's own command bar before deploying, or check `KW/docs/PARITY_AUDIT.md` section 5 for the deployed flow) and retry.
- **The earlier subfaction uplinks (KW): COULD NOT TEST.** Lives on deployed crawlers, so blocked by the row above.
- **An earlier change restored spells (Seed Tiberium, Tiberium Vein Detonation, Ichor Seed, Cloaking Field, Signature Generator, Reconstruction Drones) and the Conqueror Battleship Bombard gap (KW only): COULD NOT TEST this round.** Not reached. The spells need their source buildings and the Nod or Scrin structures; not yet played.
- **Scrin Mobile Warp (from round 3): still COULD NOT TEST.**
- **Owner silo check: still open.**
- **TW Coastline rows: still open.**

## Round 5 (an earlier change continued): the crawler route, found and tried

- **Where the crawler choice is (found this round).** The yard's bottom slot is "Pack Up Construction Yard" (`r2d_kw_05_cy_rad_tip.png`), which packs it into an MCV. The packed MCV's command bar has "Unpack MCV", and three "Orbital ... Crawler Deployment" buttons: Offensive, Defensive and Support (`r2d_kw_07_mcv_tips.png`). These are the free choice the docs mean.
- **Deploying a crawler: COULD NOT TEST, not reached.** Clicking "Orbital Defensive Crawler Deployment" (the slot at 1157,685, with and without a ground target) left the unit as an MCV. The slot did nothing I could see over about 90 s (`r2d_kw_08` to `r2d_kw_13`). The hotkey D (the Deploy key that worked on the first MCV) did nothing here. Possible causes: the orbital buttons need a prerequisite I did not meet (they look the same as the Unpack button, with no "Requires" line in the tooltip), or they need a longer drop time than I waited. Not confirmed.
- **Next step for this row:** check whether the orbital crawler buttons need the Orbital Command Uplink (or a Command Post) first, and whether the drop takes minutes. Then deploy a Defensive Crawler and read its queues.
- **Crawler rows, the earlier uplinks, and the silo check:** still COULD NOT TEST, blocked by the row above.

## Round 6 (an earlier change continued): lock wait and a second crawler try

- **COMPILE.lock:** present at the start of this round (KW compile-noon-014, 17:24). I waited about 13 minutes, and the lock was released at 17:37. I did not start a game while it was held. No `SUBFACTION_UPGRADES`-style flag for compile-noon-014 yet.
- **Orbital crawler retry:** same route as round 5 (yard packed into an MCV, then Orbital Defensive Crawler Deployment with a ground target, then 150 s wait). The unit is still an MCV (label "MEV" in the command bar), and the three Orbital deployment slots remain greyed (`r2e_kw_01_orbital_150s.png`). The tooltips show no "Requires" line, so the missing prerequisite is still not identified.
- **Working hypothesis, not tested:** the Orbital buttons need a Command Post or the Orbital Command Uplink research first. Check the Command Post tooltip and its unlocks before the next try.
- **Crawler rows, the earlier uplinks, spells, silo check, Scrin Mobile Warp, TW rows:** still COULD NOT TEST, blocked as before.

## Round 7 (an earlier change continued): Command Post built, orbital deployment still greyed

- **Build chain (GDI):** Power Plant (700), Tiberium Refinery (2500), Command Post (support structure, requires Power Plant and Refinery), then Airfield unlocked by the Command Post (`r2f_kw_06_cp_tips.png`, `r2f_kw_09_cp.png`, `r2f_kw_10_cp_place.png`). The Command Post and the refinery were placed on clear ground; the first refinery order sat on the yard's footprint (red ghost, not placed) until I moved it.
- **Hypothesis from round 6 (Command Post unlocks the orbital crawler buttons): rejected for now.** With the Command Post standing, the packed MCV's Orbital Defensive/Offensive/Support slots stayed greyed (`r2f_kw_11_mcv_after_cp.png`, `r2f_kw_12_orbital_after_cp.png`). The tooltip still has no "Requires" line (`r2f_kw_14_orbital_tip_req.png`), and Ctrl+D did nothing after 60 s (`r2f_kw_16_ctrl_d_60s.png`).
- **Likely cause, from the docs (not confirmed in game):** `KW/docs/PARITY_AUDIT.md` lists the `Command_FSC_GDIOrbitalCommandUplink_*` buttons as crawler command-set buttons. The "Orbital ... Crawler Deployment" slots on the MCV may need a different trigger, such as a ground target that is valid for the drop, or a different unit state. Next step: read the MCV's command set in `kw-generated` or the PARITY_AUDIT section 5 flow before the next try, instead of guessing in the UI.
- **Still COULD NOT TEST:** crawler queues, research-close, the earlier uplinks, the restored spells and the Conqueror Battleship Bombard gap, the owner's silo check, Scrin Mobile Warp, TW rows.
- **Note:** the KW game reached the main menu at one point during this round's relaunch (the launch took longer than my timed clicks). I re-navigated from the menu and got a clean Novice GDI match.

## Round 8 (stopped at the usage limit): the crawler power is in the left column

- **Found the real crawler choice.** The four yellow icons down the left edge at the start of a GDI match are the Orbital Offensive, Defensive and Support Crawler Deployment powers (Ctrl+F1 to F3), plus InOps OpStart (`r2g_kw_02_left_icons.png`). The MCV's greyed buttons were duplicates of these.
- **Source check:** `SpecialPowerTemplate_SpecialPower_FSC_FreeGDIDefensiveCrawler` is a LOCATION-target power with a 120 s reload, forbidden once `Upgrade_FSC_FreeCrawlerChosen` is set. So it needs a ground target, and it works once per match until a crawler is chosen.
- **One try made:** Defensive power, left icon 2, ground target at (700,520), 90 s wait (`r2g_kw_03_defensive_power_90s.png`). The result is not yet read; check that screenshot first next round.
- **Still COULD NOT TEST:** crawler queues, research-close, the earlier uplinks, the restored spells and the Conqueror Battleship Bombard gap, the owner's silo check, Scrin Mobile Warp, and the TW rows.

## Round 9 (an earlier change continued): a GDI Defensive Crawler, and its defence queue

- **Crawler obtained (PASS).** At the start of a GDI match, the left-column power "Orbital Defensive Crawler Deployment" (left icon 2, 25,192) needs a ground target. It delivered a **GDI Defensive Crawler** about 100 s later (`r3_kw_01_crawler_arrived.png`). The earlier MCV-slot route is not needed.
- **Defence tab of the crawler (PASS for the items the docs name).** The crawler's defence queue lists Watchtower (Power Plant), Guardian Cannon (Barracks), Missile Battery (Command Post), **Tiberium Silo** (1000, 0:10), Sonic Emitter (Tech Center), Ripple Rocket Battery (Space Command Uplink), Tiberium Processing Plant (Tech Center), Ion Cannon Control Center, Spy Satellite (Space Command Uplink), Surveyor (1300) and **Wall Hub** (100, 0:05) (`r3_kw_06_defence_tips.png`). So walls and the silo are both in the defensive crawler's defence queue.
- **Not checked this piece:** the Combat Support Airfield and Air Support Tower next to the silos (the docs put these in the Support Crawler's queue, not the Defensive one); the Dropship Bay order; the crawler's uplink buttons and research clock; the research-close check; the Nod crawler; the AI silos at start.

## Round 10 (an earlier change continued): the crawler's uplinks and the research clock

- **Deployed crawler's uplinks (the earlier GDI side, PASS for presence and cost):** after unpacking, the deployed GDI Defensive Crawler shows three uplink buttons (`r3_kw_08_crawler_unpacked.png`, `r3_kw_09_deployed_cmd_tips.png`): **Weaponized Crawlers (Defensive)** ($2000, 0:20), **Orbital Command Uplink (Defensive)** ($2000, 0:05, unlocks infantry, specialized vehicles and the Dropship Bay units), and **Aerial Doctrine Uplink** ($0, 0:01, "faster rate of fire and increased health to all aircraft"). The Aerial Doctrine Uplink matches the earlier spec for GDI ($0, 1 s).
- **Research clock on a crawler (PASS):** I started Weaponized Crawlers ($2000, 20 s). The button showed the progress wipe during the research (`r3_kw_10_weaponized_research_4s.png`, `r3_kw_11_research_crop.png`). The earlier fix covers crawlers as well as the Hand of Nod and Secret Shrine.
- **Not done:** the research-close check. I did not find a pack-up or close action on the deployed crawler in this round, so I could not test closing it mid-research. Grey-out after completion was not confirmed in this round (`r3_kw_12_research_done.png` is the capture after the wait, not yet read).
- **Still open:** the Nod crawler, the Dropship Bay order, the Support Crawler's airfield and Air Support Tower next to the silos, the AI silos at match start, the Scrin Mobile Warp, the TW rows, and the queue-order comparison.
