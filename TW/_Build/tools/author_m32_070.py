"""M-32 (TW 0.1.7): the localisation sweep applied to data/mod.str of compile-112-069 -> compile-112-070.

Source of the texts: _shared/docs/localisation_sweep_TW.json (M-31) with the owner's decisions of 2026-11-20 applied as OVERRIDES below
(each override says which decision and which data it comes from). Every label is asserted against the live 069 text before it is changed.
Strings only: data/mod.str is the single changed byte stream; objects, manifests and scripts are not touched.
Writes compile-112-070/release-root/data/mod.str and reports/author-m32-070.json.
"""
import json, re
from pathlib import Path
B = Path(__file__).resolve().parents[1]
R = B.parents[1]
SRC = B / 'compile-112-069/release-root/data'
OUT = B / 'compile-112-070/release-root/data'
N = '\\n'  # mod.str stores a line break as the two characters backslash and n

SWEEP = json.load(open(R / '_shared/docs/localisation_sweep_TW.json', encoding='utf8'))['labels']

# label -> (old text asserted against 069, new text). Decision numbers are the owner's of 2026-11-20 (M-32).
OVR = {
    # D1/D3: Battle Drones names every affected unit; the three buildings are the word 'structures' (D3, never a structure by name)
    'UpgradeDesc:GDIBattleDrone': ('Upgrades Autonomous Repair Drones with a Machine Gun',
        f'Upgrades Autonomous Repair Drones with a Machine Gun{N}Affects Combat Engineers, Guardian MRTs, Orca Battle Fortresses and GDI structures.'),
    'Desc:GDIBattleDrone': (f'Upgrades all Autonomous Repair Drones with a Machine Gun{N}{N}Left-click to begin researching',
        f'Upgrades all Autonomous Repair Drones of Combat Engineers, Guardian MRTs, Orca Battle Fortresses and GDI structures with a Machine Gun{N}{N}Left-click to begin researching'),
    # D1: Propaganda Speakers names all its units (data: Reckoner, Purifier Warmech, Dark Twilight, Leviathan Airship)
    'UpgradeDesc:PropagandaBuff': ('Heals and increases the combat effectiveness of nearby allied Infantry',
        f'Heals and increases the combat effectiveness of nearby allied Infantry{N}Affects Nod vehicles and aircraft: Reckoner, Purifier Warmech, Dark Twilight, Leviathan Airship.'),
    # D3: Quad Turrets, structures by the word 'structures'
    'UpgradeDesc:NODQuadTurrets': ('Upgrades the Turret Hub with an additional Turret', 'Upgrades Nod defensive structures with an additional Turret'),
    'Desc:UpgradeNODQuadTurrets': (f'Upgrades all Defense Turret Hubs with an additional turret{N}{N}Left-click to begin researching',
        f'Upgrades all Nod defensive structures with an additional turret{N}{N}Left-click to begin researching'),
    # D3: no production building named
    'Desc:GDICeramicArmor': (f'Upgrades all Aircraft trained from the airfield with Ceramic Plating{N}Increases Armor{N}{N}Left-click to begin researching',
        f'Upgrades all GDI aircraft (Firehawk, Hammerhead Gunship, Orca Battle Fortress, Orca Fighter) with Ceramic Plating{N}Increases Armor{N}{N}Left-click to begin researching'),
    # D7, HONOR THE DATA: Ion EMP Storm acts on Lightning Spike, Storm Column, Stormrider (WEAPON_UPGRADED_02) and Phantasm (status + FX)
    'UpgradeDesc:IonEMPStorm': ("Unit or Structure's Ion weapon has a chance to EMP targets",
        f"Unit or Structure's Ion weapon has a chance to EMP targets{N}Affects Scrin aircraft, vehicles and structures: Stormrider, Phantasm and the defensive structures that fire Ion weapons."),
    'Desc:IonEMPStorm': (f"Upgrades the Ion weapons of Stormriders, Lightning Spikes, and Storm Columns{N}Ion weapons now have a chance to cause mechanical units and Structures to become temporarily disabled{N}Does not affect Storm Column's Ion Storm{N}{N}Left-click to begin researching",
        f"Upgrades the Ion weapons of Stormriders, Phantasms and Scrin defensive structures (aircraft, vehicles and structures){N}Ion weapons now have a chance to cause mechanical units and Structures to become temporarily disabled{N}Does not affect Storm Column's Ion Storm{N}{N}Left-click to begin researching"),
    # D7: Retribution Storm: the data affects exactly the four units the tooltip names (Ichor Harvester, Explorer, Stingray, Stormrider)
    'UpgradeDesc:IonRetribution': ('Spawns an Ion storm above the unit when killed',
        f'Spawns an Ion storm above the unit when killed{N}Affects Scrin vehicles and aircraft: Ichor Harvester, Explorer, Stingray, Stormrider.'),
    'Desc:UpgradeIonRetribution': (f'Ichor Harvesters, Explorers, Stingrays, and Stormriders spawn a miniature Ion Storm above their location on death as an act of vengeance upon enemies{N}{N}Left-click to begin researching',
        f'Ichor Harvesters, Explorers, Stingrays, and Stormriders (Scrin vehicles and aircraft) spawn a miniature Ion Storm above their location on death as an act of vengeance upon enemies{N}{N}Left-click to begin researching'),
    # D7: Corrosive Ichor Mix: data = Ichor Contaminator, Ichor Corrupter, Ichor Irradiator and a spore-pod structure (D3: 'structures')
    'UpgradeDesc:CorrosiveIchor': ('Upgrades the weapon to spawn a Corrosive Ichor Field',
        f'Upgrades the weapon to spawn a Corrosive Ichor Field{N}Affects Scrin vehicles and structures: Ichor Contaminator, Ichor Corrupter, Ichor Irradiator and Scrin structures.'),
    'Desc:CorrosiveIchor': (f'Upgrades the weapon of all Ichor Contaminators, Ichor Corrupters, and the Ichor Spore Pod to spawn Corrosive Ichor Fields{N}{N}Corrosive Ichor Fields damage enemy units and turns enemy human Infantry into Visceroids{N}Heals allied Tiberium-Based Units{N}{N}Left-click to begin researching',
        f'Upgrades the weapon of all Ichor Contaminators, Ichor Corrupters, Ichor Irradiators and Scrin structures (vehicles and structures) to spawn Corrosive Ichor Fields{N}{N}Corrosive Ichor Fields damage enemy units and turns enemy human Infantry into Visceroids{N}Heals allied Tiberium-Based Units{N}{N}Left-click to begin researching'),
    # D7: Planetary Devastation: six affected (Devastator Warship, Razorback, Phantasm; the drones of Planetary Assault Carrier, Mobile Warp Beacon, Conqueror Battleship)
    'UpgradeDesc:PlanetaryDevastation': ('Increases Attack Damage',
        f'Increases Attack Damage{N}Affects Devastator Warship, Razorback, Phantasm, Planetary Assault Carrier, Mobile Warp Beacon and Conqueror Battleship.'),
    'Desc:UpgradeAlienDevastation': (f"Upgrades all Devastator Warships with Explosive Ichor Shells{N}Upgrades all Razorbacks and Planetary Assault Carriers' Drones with Laser Cannons{N}Increases Attack Damage{N}{N}Left-click to begin researching",
        f"Upgrades all Devastator Warships with Explosive Ichor Shells{N}Upgrades all Razorbacks, Phantasms and the Drones of Planetary Assault Carriers, Mobile Warp Beacons and Conqueror Battleships with Laser Cannons{N}Increases Attack Damage{N}{N}Left-click to begin researching"),
    # D5: found in the modded data: Shock Trooper, Mastermind, Eradicator Hexapod, Explorer and Reaver carry SpecialPower_UseBlinkPack
    'UpgradeDesc:AlienBlinkPack': ('Allows the unit to teleport to a location on the battlefield',
        f'Allows the unit to teleport to a location on the battlefield{N}Affects Scrin infantry and vehicles: Shock Trooper, Mastermind, Eradicator Hexapod, Explorer, Reaver.'),
    'Desc:UpgradeBlinkPack': (f'Upgrades all Shock Troopers, the Mastermind, the Eradicator Hexapod, and the Conqueror Battleship with Blink Packs{N}Allows the unit to teleport around the battlefield{N}{N}Left-click icon to begin researching',
        f'Upgrades all Shock Troopers, the Mastermind, the Eradicator Hexapod, Explorers and Reavers (Scrin infantry and vehicles) with Blink Packs{N}Allows the unit to teleport around the battlefield{N}{N}Left-click icon to begin researching'),
    # D5: Raider Buggy and Cyborg Pummeler (EMP sub-objects) and the Cyborg Commando
    'UpgradeDesc:NODEMPBurst': ('Upgrades the unit with EMP Coils',
        f'Upgrades the unit with EMP Coils{N}Affects Nod infantry and vehicles: Cyborg Commando, Cyborg Pummeler, Raider Buggy.'),
    'Desc:UpgradeEmpBurst': (f'Upgrades all Raider Buggies, Cyborg Pummelers, and The Cyborg Commando with EMP Coils{N}{N}Left-click to begin researching',
        f'Upgrades all Raider Buggies, Cyborg Pummelers, and the Cyborg Commando (Nod infantry and vehicles) with EMP Coils{N}{N}Left-click to begin researching'),
    # D5: production-speed flags sit on the Scrin production structures and the Mobile Warp Beacon
    'UpgradeDesc:AdvancedProduction': ('Allows faster and cheaper production of units',
        f'Allows faster and cheaper production of units{N}Affects Scrin structures and the Mobile Warp Beacon.'),
    'Desc:AlienAdvancedProduction': (f'Allows faster and cheaper production of all Scrin units{N}Produces Units 10% faster{N}Lowers the cost of all scrin units by 10%{N}{N}Left-click to begin researching',
        f'Allows faster and cheaper production of all Scrin units from Scrin structures and the Mobile Warp Beacon{N}Produces Units 10% faster{N}Lowers the cost of all scrin units by 10%{N}{N}Left-click to begin researching'),
}
# sweep rows replaced by an override above (the sweep's Quad Turrets and Ceramic rows are superseded by D3)
SKIP_SWEEP = {'UpgradeDesc:NODQuadTurrets', 'Desc:UpgradeNODQuadTurrets', 'Desc:GDICeramicArmor'}


def label_re(k):
    return re.compile(r'(^' + re.escape(k) + r'\r\n")(.*?)("\r\nEND)', re.S | re.M | re.I)


def main():
    s = (SRC / 'mod.str').read_bytes().decode('latin1')
    plan = {}
    for k, v in SWEEP.items():
        if k in OVR or k in SKIP_SWEEP: continue
        plan[k] = (v['old'], v['new'])
    plan.update(OVR)
    log = []
    for k, (old, new) in plan.items():
        rx = label_re(k); ms = list(rx.finditer(s))
        assert ms, k
        m = ms[-1]  # a label can appear twice (stock text, then the later authored one that wins): the LAST entry is the live one
        assert m.group(2) == old, ('live 069 text differs from the expected old text', k, m.group(2))
        assert new != old, k
        s = s[:m.start(2)] + new + s[m.end(2):]
        log.append(dict(label=k, old=old, new=new))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'mod.str').write_bytes(s.encode('latin1'))
    (B / 'reports/author-m32-070.json').write_text(json.dumps(dict(task='M-32', edition='TW', labels_changed=len(log), changes=log), indent=1, ensure_ascii=False), encoding='utf8')
    print('labels changed', len(log))


if __name__ == '__main__':
    main()
