# The KW AI and the uplink roster units (earlier work (A) KW 0.1.5, the earlier KW 0.1.8)

**Status: cause found in the KW engine, fixed in data, OWNER TEST.** KW 1.2 sorts the unit builder's candidates
by KindOf bits before the Shape pick, which turned Firestorm's Hard/Brutal "BEST 0.25" into a fixed pick of the heaviest
KindOf class instead of a mix (full analysis: `docs/AI_PERSONALITIES.md`). 0.1.8 gives every family personality an
explicit build mix (`UnitOverride`, exact probabilities) that includes every uplink roster unit below, and replaces
"BEST" with "MIDDLE" on Hard/Brutal. The data comparison of earlier work below still holds: the roster is reachable exactly as in TW.

## The report

After earlier work the KW AI gets its crawler, but in the owner's skirmishes it never builds or uses the units the uplinks
unlock (the Salamander and the like). The TW AI does.

## How the AI reaches a roster unit (both editions)

1. The AI's first crawler arrives as an AI copy, `FR_AI_FSC_<F><Role>Crawler_*` (`_Build/source/kw-generated/CrawlerAI.xml`).
   The role is random (Offensive, Defensive or Support).
2. On creation the copy grants its role's uplink and weapons upgrades (`ModuleTag_FR_AutoUplink`, `ModuleTag_FR_AutoWeapons`).
3. Every roster unit needs exactly one uplink (`GameDependency NeededUpgrade`). With it, the unit's build command is live in
   the AI crawler's command set and in the ordinary factory of its type.
4. The AI's unit builder considers a unit only if its `SkirmishAIInformation UnitBuilderStandardCombatUnit` is set.

So an AI owns **one** uplink's roster unless it later builds and deploys a paid crawler of another role and researches
that uplink there (the uplinks carry `SkirmishAIHeuristic="IMPORTANT"` in both editions). A Salamander needs the Nod
**Support** uplink: a Nod AI that rolled Offensive or Defensive cannot build one until it does that.

## TW against KW, layer by layer

| Layer | TW | KW | Same? |
|---|---|---|---|
| AI crawler copies (objects, grants, command sets) | `TW/_Build/source/CrawlerAI.xml` | `kw-generated/CrawlerAI.xml` | yes; KW adds only the earlier AI-deploy route and the opening silos |
| AI crawler production queues | untyped (TW has no queue types) | AIRCRAFT/VEHICLE/INFANTRY + UPGRADE + OTHER_STRUCTURE, matching each roster unit's `ProductionQueueType` | equivalent |
| Uplink and weapons upgrades | `SkirmishAIHeuristic="IMPORTANT"` | same | yes |
| Roster unit prerequisites | `NeededUpgrade` = its uplink | same | yes |
| Roster unit AI flag `UnitBuilderStandardCombatUnit` | True | True, **checked in the compiled stream** | yes |
| Roster unit build commands (`UNIT_BUILD`) | stock layout | byte-identical to stock KW's | yes |
| Ordinary factories offering roster units (Air Tower, Hangar, War Factory, Drop Zone/War Factory, Barracks, Hand of Nod, Warmech Facility, Reclamator Hub) | `inputs/tw-commandsets.json` | compiled command sets | yes (KW lists four squads in the Barracks/Hand of Nod instead of the Dropship Bay, reviewed in earlier work) |
| Mobile crawler AI unpack hook (`AISpecialPowerUpdate`, `SPECIAL_POWER_BUILD_CONYARD`) | present | same | yes |
| Skirmish personalities | Firestorm's | the same recovered Firestorm personalities; subfactions get copies | yes |

## The dump (compiled `compile-noon-007`)

`python tools/dump_ai_roster_c38.py` -> `reports/ai-roster-c38.json`: for every uplink-gated unit, the uplink, the
compiled AI flag, the queue type, every compiled command set that offers it, TW's frozen sets, and the AI crawler copy that
grants the uplink, offers the unit and has the matching queue. Result: 46 roster units reachable by the AI exactly as in TW;
5 more (`FSC_GDITitan_EP1`, `FSC_NODCyborgCommando_EP1`, `FSC_NODEnlightenedSquad`, `FSC_NODHighConfessor`,
`FSC_NODReaperSquad`) are offered by no factory in **either** edition (unused data).

| Uplink | Units the AI can build once it has it |
|---|---|
| GDI Orbital Command, Aircraft (Support crawler) | Arcus, Hammerhead EP1, Hurricane, Orca EP1, Paladin |
| GDI Orbital Command, Vehicle (Offensive crawler) | Bulldog, Hunter Tank, Mammoth Tank EP1, Mastodon, Sheppard Tank, Shockwave, Wolf |
| GDI Orbital Command, Infantry (Defensive crawler) | Armadillo, Commando (EA), Disruptor, Jetpack Trooper, Orca Battle Fortress, Rhino, Thunderhead, Titan, Zone Defender, Zone Enforcer, Zone Lancer |
| Nod Subterranean Operations, Aircraft (Support crawler) | Basilisk, Cobra, Harpy, **Salamander**, Siren, Viper |
| Nod Subterranean Operations, Vehicle (Offensive crawler) | Centurion, Eiffel, Flame Tank EP1, Montauk, Scorpion Tank EP1, Stealth Tank EP1, Widow |
| Nod Subterranean Operations, Infantry (Defensive crawler) | Avenger, Decimator, Indra, Mantis, Obliterator, Spider Drone, Templar, Terror Drone, Toxin Tank, Underminer |

Personalities by Side (12 skirmish personalities each): GDI, Steel Talons, ZOCOM build the GDI list; Nod, Black Hand,
Marked of Kane build the Nod list; Scrin and its subfactions have no uplinks.

## What an earlier change left open, and how an earlier change settled it

An earlier change named two candidate causes. Cause 2, the KW engine's unit builder, is confirmed by static analysis (earlier work,
`docs/AI_PERSONALITIES.md` (b)): the candidate sort is new in KW 1.2 and the "BEST" pick anchors on the list's first entry.
Cause 1, the roll, still applies by design: an AI owns one uplink (its first crawler's role) until it builds and deploys
another crawler, so it builds only that uplink's roster. The 0.1.8 mix lists every roster unit; the entries of uplinks the
AI does not own simply do not take part.

Per-personality shares of each roster unit: `reports/ai-build-c40.json` (`roster_in_mix`), from `tools/dump_ai_build_c40.py`.

Live check (OWNER TEST): skirmish, Brutal Nod and Brutal GDI AIs allied with you (bases visible), 15+ minutes. For each AI
note its crawler role, then whether it builds that role's roster units (table above) from the crawler or the ordinary
factory, alongside its core units.
