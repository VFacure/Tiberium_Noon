# Techs with no working effect in the modded data

Written for Star/Opus. Rule (owner, 2026-11-20): a tech whose affected units cannot be found in the **modded** data after a real search is not guessed at; it is listed here and its text is left unchanged.

**What was searched, for every entry:** the decompiled mod stream (`GameObject`, `UpgradeTemplate`, `LogicCommand`, `LogicCommandSet` of the shipped build, over the stock streams 1.0 to 1.9) for the upgrade id in any module of any object (`TriggeredBy`, `RequiredUpgrade`, `UpgradeRequired`, `ConflictsWith`, `DisplayUpgrade`), for the research command and for the command sets that carry it. A tech counts as working when at least one playable object has a module that the upgrade triggers (status bits, model conditions, sub-objects, spawn, special power, death effect, weapon or armour set condition).

## TW (compile-112-069/070)

| Tech (id) | What was checked | Finding |
|---|---|---|
| Ichor Channeling Network (`Upgrade_ChannelingNetwork`) | `Command_PurchaseUpgradeChannelingNetwork` sits in `AlienControlCenterCommandSet`, so the button is on the Scrin Control Center. No object of the mod stream (nor stock) references the upgrade; the Ravager and Corrupter have no tunnel module or tunnel command gated by it. | **Researchable but does nothing.** Text unchanged (it promises Tunnel Networks between Ichor Fields). |
| Plasma Disc Launchers (`Upgrade_AlienShockTrooperPlasmaDiskLauncher`) | Stock `AlienShockTrooper` and `AlienShockTrooperSquad` reference it (4 and 2 places); the modded Shock Trooper objects no longer do (Shock Pods replaced it). The research command stays in `AlienShockTrooperSquadCommandSet_Capture`. | **No effect in the mod.** Text unchanged. |
| Composite Armor (`Upgrade_GDICompositeArmor`) | `Command_UpgradeCompositeArmor` is in no command set of the mod, and no object references the upgrade. | Unreachable in game and no effect. Text unchanged. |
| Laser Capacitor (`Upgrade_NODTechCenterLaserCapacitor`) | `Command_UpgradeNODLaserCapacitor` is in no command set, no object references the upgrade. | Unreachable and no effect. Text unchanged. |
| Confessor (`Upgrade_NODConfessorUpgrade`) | `Command_NODConfessorUpgrade` is in no command set; only `NODMilitantB` references the upgrade. | Unreachable. Text unchanged. |

## KW (compile-noon-007 and compile-noon-008)

None found. The KW audit (`KW/reports/tech-audit-m32.json`, run on the earlier source) shows no directly triggered object for Battle Drones, but the repair drones that the Engineer, Guardian MRT, Orca Battle Fortress and the production structures spawn carry the Battle Drone gun (`render_GameObject_GDI*RepairDrone.xml`), so the tech works and its text was rewritten. Blink Packs, EMP Retrofitting, Ionizing Atmosphere and Advanced Wormhole Production work through special powers, sub-objects and spawn behaviours (the earlier findings); the Uplink techs work by unlocking rosters. The five TW dead techs above exist in KW with the same data and the same state; KW's own stock streams were not re-checked for them.
