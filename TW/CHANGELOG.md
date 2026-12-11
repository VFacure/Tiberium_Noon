# Changelog: Tiberium Noon, Tiberium Wars edition

## 1.0.2 (2026-12-11)

**Changes**
- Zone Defenders now need the Orbital Command Uplink (Defensive), like Zone Lancers and Zone Enforcers, instead of the Space
  Command Uplink. They stay in every queue they were in (`docs/ZONE_DEFENDER_GATE.md`).

## 1.0.1 (2026-11-30)

**Fixes**
- Formation ghosts: 40 units drew their body model as the formation-move ghost (a large coloured sheet, reported on the Hunter
  Tank) or had no ghost state at all. Each now shows the stock preview of the nearest stock unit: the Hunter, Paladin,
  Sheppard and Shockwave tanks, the Rhino and Thunderhead (all ranks), Juggernaut and Mammoth EP1, Mastodon, Bulldog, the GDI and
  Nod crawlers (also while the Support Crawler flies), Arcus, Orca EP1, Paladin, Hurricane, Hammerhead EP1, Centurion, Eiffel,
  Montauk, Underminer, Scorpion Tank EP1, Widow, Flame Tank EP1, Cobra, Harpy, Salamander and Basilisk
  (`docs/FORMATION_GHOSTS.md`).

## 1.0 (2026-11-30): first stable release

No gameplay change from 0.1.16: the version label is the only difference. Everything below came after the fork
(0.1.0, 2026-11-19), which started as the owner's play-tested predecessor build (`compile-112-064`, v1.12-r11) merged with
its Firestorm 1.12 base into one standalone archive, renamed to Tiberium Noon.

**One archive**
- The predecessor's two archives (the addon and the Firestorm base) became one `Tiberium_Noon.big`, byte-proven against the
  old two-archive layout, so every part of the mod, campaign missions included, can be edited (0.1.0).

**Interface**
- The stock Tiberium Wars main menu, logo and background video (0.1.1, 0.1.2), and the stock skirmish loading screen (0.1.9).
- Campaign mission names are the stock ones (0.1.9).
- No `[FS]` prefix or `(FS)` suffix on map names. The stock skirmish maps Firestorm hid are listed again, except the 13
  that Firestorm remade; 12 vanilla-only stock maps are back (0.1.14, 0.1.15).

**Balance and tech**
- Tiberium Silo and Scrin Growth Accelerator balance (0.1.3).
- The owner's tweak lists, with one master production queue order everywhere (0.1.9).
- The tech icons and texts were audited and fixed, and the approved tech coverage is in, with every proposal unit
  reachable at least twice (0.1.4, 0.1.5). The tech and upgrade labels were localised (0.1.7).
- Air Supremacy was removed (0.1.5).
- Six Firestorm spells restored (0.1.11). Spell parity with the KW edition closed, the Conqueror Battleship's bombard
  included (0.1.12).

**Units**
- Zone Lancers and Zone Enforcers jump like Zone Troopers (0.1.5), with the Zone Trooper's jump fumes (0.1.6) lasting the
  whole flight for every jumping unit (0.1.8).
- Combat Support Airfields: the GDI Combat Support Airfield and the Nod Air Support Tower, built from the Support Crawler,
  with their Kane's Wrath models (0.1.10).
- Formation ghosts are faint, striped ghosts again for the Wolf, Stealth Tank EP1, Indra, Raider Tank EP1, Colossus, Devil's
  Tongue, Enlightened squad, Purifier and Terror Drone, which drew a large coloured sheet (0.1.16).

**Crawlers and AI**
- Crawler production queues and the AI's opening: the AI fields its crawlers, and its first crawler comes with two silos
  (0.1.4).
- In campaign, the free-crawler choice stays available until a crawler is picked; missions that hand an AI base to the player
  no longer switch it off (0.1.16).

**Fixes**
- The crash at skirmish start: the data stream is in dependency order, so no asset loads as NULL (0.1.13).
