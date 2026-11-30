"""Classify each (unit, tech) as counted / ability-unlock / cosmetic-only, same-faction techs only.
Usage: python finalize.py TW|KW  (reads coverage_<ED>.json, writes final_<ED>.json)"""
import json, re, sys, collections
ed = sys.argv[1]
d = json.load(open(f"coverage_{ed}.json"))
NONEFF = {"AudioLoopUpgrade>TriggeredBy", "GameObject>DisplayUpgrade", "GameObject@WorldMapArmoryUpgradesAllowed",
          "SubObjectsUpgrade>TriggeredBy"}
# Ability unlocks whose gate lives in stock TW data (not in this repository); the unit-side evidence is the
# model condition / sub-object switch. Counted, marked "ability".
ABILITY = {("GDIGrenadeSoldierSquad", "Upgrade_EMPGrenades"), ("GDIFireHawk", "Upgrade_FirehawkStratofighterBooster"),
           ("AlienShockTrooperSquad", "Upgrade_AlienShockTrooperBlinkPack"),
           ("NODTerrorDrone", "Upgrade_NODDisruptionModules"), ("NODHarvester", "Upgrade_NODDisruptionModules"),
           ("NODScorpionBuggy", "Upgrade_NODEmpBurst"), ("NODPummelerSquad", "Upgrade_NODEmpBurst")}
# Unit-local purchases that are the unit's own option menu, not a tech; reported but marked.
OWN = {"Upgrade_ActivateVenomStealth", "Upgrade_AvatarBeamCannon", "Upgrade_AvatarEnergyShield",
       "Upgrade_AvatarInvisibility", "Upgrade_AvatarWebLauncher", "Upgrade_BehemothGrenadeLauncher",
       "Upgrade_BehemothRailguns", "Upgrade_BehemothRocketPod"}


def fac_of_host(h):
    h = re.sub(r"^FSC_", "", h)
    return "GDI" if h.startswith("GDI") else "NOD" if h.startswith("NOD") else "Scrin" if h.startswith("Alien") else "?"


tech_fac = {t: {fac_of_host(h) for h in v["hosts"]} for t, v in d["techs"].items()}
rows = {}
for u, v in d["units"].items():
    if v.get("missing"):
        continue
    counted, ability, own, cosmetic, foreign = [], [], [], [], []
    for t, ev in v["techs"].items():
        if v["faction"] not in tech_fac[t]:
            foreign.append(t); continue
        cx = {re.sub(r".*\[(.*)\]", r"\1", x) for x in ev}
        eff = cx - NONEFF
        if (u, t) in ABILITY:
            ability.append(t)
        elif not eff or eff == {"ModelConditionUpgrade>TriggeredBy"}:
            cosmetic.append(t)
        elif t in OWN:
            own.append(t)
        else:
            counted.append(t)
    rows[u] = dict(faction=v["faction"], cost=v["cost"], kindof=v["kindof"], producers=v["producers"],
                   counted=sorted(counted), ability=sorted(ability), own=sorted(own), cosmetic=sorted(cosmetic),
                   foreign=sorted(foreign), n=len(counted) + len(ability) + len(own))
json.dump(dict(techs=d["techs"], tech_fac={k: sorted(v) for k, v in tech_fac.items()}, units=rows),
          open(f"final_{ed}.json", "w"), indent=1)
s = lambda xs: " ".join(x.replace("Upgrade_", "") for x in xs)
for u, r in sorted(rows.items(), key=lambda kv: (kv[1]["faction"], kv[1]["n"], kv[0])):
    print(f"{r['faction'][:3]} {r['n']} {u} ${r['cost']} | {s(r['counted'])} | abil:{s(r['ability'])} own:{s(r['own'])} | cos:{s(r['cosmetic'])}")
