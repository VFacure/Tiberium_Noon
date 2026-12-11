# Testing Tiberium Noon (TW)

## What is proven from data

`tools/verify_merge.py` (report `reports/verify-merge-<version>.json`) proves, entry by entry, that
`Tiberium_Noon.big` gives the game exactly the files the old two-archive layout gave it, except the version label and the
main menu revert (`docs/MAIN_MENU_REVERT.md`). The gameplay validators of the last play-tested build (`_Build/tools/verify_gameplay.py`,
`verify_warfactory_064.py`) pass on the data build the merged archive carries byte for byte. None of this starts
the game.

## What only the owner can check

The live test is simple: **Tiberium Noon 0.1.4 must play exactly like the final two-archive release v1.12-r11**, except the balance change of
`docs/BALANCE_CHANGES.md` and the earlier changes (items 8 to 10 below).

1. **Start.** Pick `Tiberium_Noon` in the mod list; the game loads to the main menu. The main menu looks like stock
   Tiberium Wars (stock screen, stock animated background); the custom Firestorm menu is gone. The mod name label reads
   *Tiberium Noon V0.1.6* where the game shows the mod name (the stock menu may not show it; that is fine). Music and the
   other windows are unchanged.
2. **Skirmish, each faction (GDI, Nod, Scrin).** The yard menus are as in v1.12-r11. Nod: the **War Factory** is in
   slot 4, right after the Hand of Nod. The AI crawler-dispatch button is **not** in your own yard.
3. **AI.** Skirmish AI opponents send out their crawlers and build normally (they keep their hidden dispatch button).
4. **Crawlers.** Choose a free crawler; it arrives, unpacks and produces its queues.
5. **Campaign.** Start one GDI, one Nod and one Scrin mission; briefing, loading screen and mission start as before.
6. **Loading screens and long games.** One long match (the archive is now 3.05 GB; the engine reads entries past
   3 GB for the first time, mainly the base's shaders and map libraries; a missing shader or water effect would show it).
7. **The old mod still works next to it**: the previous mod folder in `Mods\` still starts and plays.

8. **Defensive Crawler queue.** Deploy a GDI Defensive Crawler: its vehicle queue starts with Pitbull (Falcon), Predator,
   Harvester, MCV, MRT, in the War Factory's order. Nod: Attack Bike, Scorpion Buggy, Raider Tank, Harvester, MCV. The GDI Support
   Crawler's vehicles are now Pitbull, Predator, Harvester, MCV, MRT.
9. **AI opening silos.** A GDI or Nod skirmish AI gets two Tiberium Silos beside its opening crawler, and its income
   shows the +80 ticks. *Seen live once for the GDI AI (`reports/b07/silos-gdi-ai-plus80-crop.png`); Nod not yet seen.*
10. **Tech icons and tooltips (earlier work, `docs/TECH_AUDIT.md`).** The Nod Centurion shows Charged Particle Beams and Electromagnetic
    Plating (not two CPB icons); the Mammoth Mk IV tooltip lists Rail Guns (Tech Center) and Rail Accelerators.

**PENDING LIVE TEST (2026-11-19):** items 8, 10 and the Nod half of 9 were not checked on screen (the owner needed the PC).

11. **Tech coverage (earlier work, `docs/TECH_COVERAGE_IMPLEMENTED.md`).** With the tech bought: Zone Troopers fire faster with Rail
    Accelerators; Zone Defenders hit harder with Resonance Amplifiers; Zone Lancers and the Zone Commando reach further with the
    Laser Range-Finder; the Paladin's laser hits harder with Overkill; the GDI Support Crawler fires its upgraded rockets only after
    Thermobaric Missiles (Weaponized alone: base rockets); Electromagnetic Plating on the Avenger, Beam Cannon, Flame Tank, Specter,
    Spider Drone, Vertigo, Harvester, Terror Drone, Defensive Crawler and Phantom; Cybernetic Augmentation on Cyborgs, Reaper,
    Obliterator, Templars; Advanced Articulators on Buzzers; Ionizing Hulls on the Mechapede. Each unit shows the new icon and the
    tooltip lists the tech.
12. **Disruption Modules.** After research: a Nod Harvester stays stealthed while docking; a Terror Drone and a Phantom are
    stealthed while standing still (and lose it when firing or moving). The Disruption Tower is unchanged.
13. **Air Supremacy is gone.** The Airfield has no Air Supremacy button; Orcas, Firehawks and Hammerheads still spawn, fly
    and fight normally (their Lua handlers were removed) and are not promoted by anything.
14. **Jump jets.** Zone Lancers and Zone Enforcers have the Zone Troopers' two jump-jet buttons and jump like them; the
    animation is their airborne one (no dedicated jump art). Garrison and Call for Transport still work. Zone Defenders already had it.

15. **Jump jet fumes (earlier work, `docs/JUMP_JET_FUMES.md`).** When Zone Lancers and Zone Enforcers jump, each soldier shows the Zone
    Trooper's take-off burst, fire at its back while airborne and a fire-and-smoke trail behind it, as a Zone Trooper does.
16. **Jump jet fumes for the whole flight (earlier work, `docs/JUMP_JET_FUMES.md`).** Zone Troopers, Zone Defenders, Zone Lancers and Zone Enforcers
    (and the Commando) on a long jump: the thruster fire and the fire-and-smoke trail stay on the unit for the whole flight (the
    trail used to last 1.5 s) and stop at landing.

**PENDING LIVE TEST (2026-11-19):** items 11-14 were built and proven in the data only; the owner needed the PC.
**PENDING LIVE TEST (2026-11-20):** item 15 was built and proven in the data only; the owner is using the PC.
**OWNER TEST (2026-11-20):** item 16 was built and proven in the data only; workers no longer boot the game.

Report anything that differs from v1.12-r11. A difference is a bug of the merge, since the data is the same.
17. **The earlier tweak lists (0.1.9, `docs/BALANCE_0.1.10.md`).** Owner test: GDI/Nod Dropship Bay lists equal the Defensive Crawler's; the GDI Barracks builds Zone Defender (needs the Orbital Command Uplink (Defensive) since 1.0.2) and Zone Commando;
    Mammoth MK.II and Eiffel come only from their powers; MARV, Mammoth Walker, Redeemer, Dark Twilight only from the hubs; Rhino and Thunderhead only from the Reclamator Hub (Advanced Battle Lab);
    ground Mantis in the Nod Defensive Crawler and Bay; Wall Hub in every crawler; Scrin Mobile Warp Chamber builds the Carrier and the Devastator, Ichor Allocation gives $10,000;
    campaign mission names are the stock ones; the skirmish loading screen is the stock one. Not in this build: the Combat Support Airfields (DECISIONS.md).
18. **Combat Support Airfields (0.1.10).** Owner test: a deployed GDI / Nod Support Crawler offers the Combat Support Airfield / Air Support Tower next to the Tiberium Silo and the Wall Hub (after an Airfield / Air Tower); it builds, shows the KW model, damage states and portrait; own aircraft land on its four pads, repair and rearm; the recall button works.

19. **Campaign free crawlers stay until used (earlier work, 0.1.16, `docs/B42_CAMPAIGN_CRAWLERS_AND_GHOSTS.md`).** Owner test: in GDI 1-1 Pentagon
    (and 1-2 Langley, Nod 3-2 Sarajevo, Nod 4-5 Ayers Rock), do not use a free crawler power; complete the first objective (the
    Pentagon or the allied base is handed to you): the three free crawler powers stay available. Use one: the other two turn
    off, as designed. Start or restart the mission: a save made before 0.1.16 may keep the old state.
20. **Formation ghosts (0.1.16).** Owner test: select a Wolf, hold the right button and drag to draw a formation move: a
    faint, striped ghost of the Wolf shows, with no coloured sheet on the ground. Same for the Stealth Tank EP1, Indra, Raider
    Tank EP1, Colossus, Devil's Tongue, Enlightened squad, Purifier and Terror Drone.

21. **Formation ghosts of 40 more units (1.0.1, `docs/FORMATION_GHOSTS.md`).** Owner test: build a Hunter Tank, hold the right
    button and drag to draw a formation move: a faint, striped Predator-shaped ghost shows, with no coloured sheet. Spot-check a
    Rhino, a crawler (an MCV-shaped ghost), an Arcus or Orca EP1 (an Orca ghost), a Centurion (an Avatar ghost) and a Cobra (a
    Venom ghost).

**OWNER TEST (2026-11-30):** items 19-21 were built and proven in the data only; workers do not boot the game.

22. **Zone Defender requirement (1.0.2, `docs/ZONE_DEFENDER_GATE.md`).** Owner test: as GDI, the Zone Defenders are greyed out in
    the Defensive Crawler and the Barracks until the Defensive Crawler has researched the Orbital Command Uplink (Defensive), exactly
    like the Zone Lancers and Zone Enforcers; a Space Command Uplink alone does not unlock them. PENDING LIVE TEST.
