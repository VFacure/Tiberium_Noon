# Decisions for the owner (Kane's Wrath edition)

Answer after `A:` on the line under a question.

## 1. Subfaction unique units (2026-11-19)

The six subfactions now play their main faction's roster. Their unique stock units (Steel Talons Titan and Wolverine,
ZOCOM Zone Raiders, Black Hand Confessors, Marked of Kane cyborgs, Reaper-17 Shard Walkers, Traveler-59 Mastermind
and so on) are no longer buildable by players. Story scripts still spawn them directly. You said this is acceptable.
Should a later version add a subfaction's signature units back on top of the main roster, as extras?
A:

## 2. Global Conquest armies outside the map (2026-11-19)

Stage B did not change how Global Conquest places armies, and the static evidence does not explain the off-map
subfaction armies (`docs/GC_SUBFACTION_SPAWN.md`). After your Global Conquest test, please send: the map name from the
loading screen, whether a base was in the battle, how many armies took part, and where the stuck army sits when you
zoom fully out.
A:

## 3. Tech rows that show a tech the unit does not get (2026-11-19)

The full list, with the data behind each, is in `docs/TECH_AUDIT.md` under *Needs owner decision*. Nothing there was
changed. In short: Ionizing Atmosphere on seven Scrin structures; Blink Packs on the Explorer and Mastermind; Black
Templars on Militants, Confessor and two Mutant units; Sonic Weaponry on the Rhino and the two GDI rocket batteries;
Stealth Generators on the Venom. For each: remove the icon from those units' rows, or should they really get the tech?
A:

## 4. Shared or swapped tech icons (2026-11-19)

Overlord's Blessing uses Nod's Blue Tiberium Catalyst icon, while the image named for Blessing is used by Overlord's
Calling (possibly swapped in the source mod). Electromagnetic Plating shares GDI Adaptive Armor's icon; Red Tiberium
Core shares Tiberium Core Missiles' icon (no dedicated art exists). Swap Blessing/Calling? Keep the shared icons?
A:

## Two places where KW 0.1.10 and TW 0.1.9 differ (2026-11-21)

The owner asked for the same numbers in both editions. Two calls came out differently (KW: `KW/docs/BALANCE_0.1.10.md`;
TW: `TW/docs/BALANCE_0.1.10.md`):

1. **Zone Defender damage.** KW: one damage value, 210.375 BLAST, with the warhead's structure and Tiberium-based
   scalars removed, which gives exactly the Lancer's 330 DPS per squad on every ground class (in KW, LASER and BLAST are
   both 100 % on the generic armours). TW: base 393 with per-class scalars 18/27/57/81 %. Both equalise against the
   Lancer, but the per-shot values differ because the TW armour or firing data differs.
2. **"GDI Resonator."** KW: the Arbalest (its model is `STRUCTUREG_RESONATOR`, its abilities are "Activate Resonator"), all
   four weapons x1.2. TW: the Thunderhead's laser resonator x1.2.

Which "Resonator" did you mean, and should the two editions be aligned? If one reading is wrong, it is a small data
edit in that edition. Also open on TW only: an earlier change did not bring the Combat Support Airfields (item 6) into TW; KW 0.1.10
has them. See TW/DECISIONS.md.
A:
