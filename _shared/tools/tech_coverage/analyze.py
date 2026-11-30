"""Which buyable techs touch which skirmish units.
Usage: python analyze.py TW|KW  (writes coverage_<ED>.json in the current directory)"""
import sys, re, json, collections, pickle, os
from load import load_tw, load_kw

ed = sys.argv[1]
import tempfile


def cached(name, fn):
    path = os.path.join(tempfile.gettempdir(), f"tech_coverage_{name}.pkl")
    if os.path.exists(path):
        return pickle.load(open(path, "rb"))
    value = fn()
    pickle.dump(value, open(path, "wb"))
    return value


db = cached("tw", load_tw)
if ed == "KW":
    kw = dict(cached("kw", load_kw))
    for k, v in db.items():  # assets KW keeps only in compiled inputs
        kw.setdefault(k, (v[0], "TW-fallback:" + v[1]))
    db = kw

by = collections.defaultdict(dict)
for (t, i), (el, src) in db.items():
    by[t][i] = el
tag = lambda e: e.tag.split("}")[-1]
SKIP = re.compile(r"Filter|Dependency|Prerequisite|Thing$|RequiredObject|AllowedTo|Garrison|ContainerFilter|Rally|Passenger|MemberTemplateStatusInfo|ObjectStatusOfContained")


def tokens(el, ctx=False):
    """Every attribute/text token of el, skipping prerequisite and target-filter blocks.
    With ctx, yields (context, token) where context is 'Module>Tag[@attr]'."""
    stack = [(el, "")]
    while stack:
        e, path = stack.pop()
        if e is not el and SKIP.search(tag(e)):
            continue
        here = (path + ">" + tag(e)) if path else tag(e)
        short = ">".join(here.split(">")[-2:])
        for k, v in e.attrib.items():
            if SKIP.search(k):
                continue
            for tk in re.split(r"[\s,]+", v):
                if tk:
                    yield ((short + "@" + k), tk) if ctx else tk
        if e.text and e.text.strip():
            for tk in re.split(r"[\s,]+", e.text.strip()):
                yield (short, tk) if ctx else tk
        stack.extend((c, here) for c in e)


upg = {i: dict(type=el.get("Type"), cost=int(float(el.get("BuildCost", "0") or 0)), time=el.get("BuildTime"),
               name=el.get("DisplayName")) for i, el in by["UpgradeTemplate"].items()}
cmds = {}
for i, el in by["LogicCommand"].items():
    cmds[i] = dict(type=el.get("Type"), upg=[c.text.strip() for c in el.iter() if tag(c) == "Upgrade" and c.text],
                   obj=[c.text.strip() for c in el.iter() if tag(c) == "Object" and c.text])
csets = {i: [c.text.strip() for c in el.iter() if tag(c) == "Cmd" and c.text] for i, el in by["LogicCommandSet"].items()}
objs = by["GameObject"]
kindof = lambda el: set((el.get("KindOf") or "").split())

PRODUCERS = {
 "GDI": ["GDIBarracks", "GDIWarFactory", "GDIAirTower", "GDIReclamatorHub", "FSC_GDIOffensiveCrawler_Deployed",
         "FSC_GDIDefensiveCrawler_Deployed", "FSC_GDISupportCrawler_StructureAircraft"],
 "NOD": ["NODHandOfNOD", "NODWarmechFacility", "NODHangar", "NODSecretShrine", "NODDropZone",
         "FSC_NODOffensiveCrawler_Deployed", "FSC_NODDefensiveCrawler_Deployed", "FSC_NODSupportCrawler_StructureAircraft"],
 "Scrin": ["AlienPortal", "AlienWarpChasm", "AlienGateway", "AlienWarpBeacon", "AlienMobileWarpBeacon"],
}
EXTRA = {"GDI": ["FSC_GDIOffensiveCrawler", "FSC_GDIDefensiveCrawler", "FSC_GDISupportCrawler"],
         "NOD": ["FSC_NODOffensiveCrawler", "FSC_NODDefensiveCrawler", "FSC_NODSupportCrawler"], "Scrin": []}
TYPO = {"AlienStormRider": "AlienStormrider"}
# stock purchase commands absent from the decompiled mod stream (stock TW data); mapped by their stock names
STOCK_CMDS = {"Command_PurchaseUpgradeTankRailgun": "Upgrade_GDIArmoryRailgunTech",
              "Command_PurchaseUpgradeBlinkPack": "Upgrade_AlienShockTrooperBlinkPack",
              "Command_PurchaseUpgradeForcefieldGenerator": "Upgrade_AlienReactorForcefieldGenerator",
              "Command_UpgradeNODDozerBlades": "Upgrade_NODDozerBlades",
              "Command_UpgradeNODEmpBurst": "Upgrade_NODEmpBurst",
              "Command_PurchaseUpgradeTiberiumInfusion": "Upgrade_TiberiumInfusion",
              "Command_PurchaseUpgradeStratofighterBooster": "Upgrade_FirehawkStratofighterBooster"}
for c, u in STOCK_CMDS.items():
    if c not in cmds and u in upg:
        cmds[c] = dict(type="PLAYER_UPGRADE", upg=[u], obj=[], stock=True)


def build_list(oid):
    el = objs.get(oid)
    if el is None:
        return []
    out = []
    for c in csets.get(el.get("CommandSet"), []):
        if c in cmds:
            if cmds[c]["type"] == "UNIT_BUILD":
                out += cmds[c]["obj"]
        elif c.startswith("Command_Construct"):
            out.append(c.replace("Command_Construct", ""))
    return [TYPO.get(o, o) for o in out]

# every object any skirmish/non-skirmish producer builds counts as "another unit" (walk stops there)
all_built = set()
for oid in objs:
    all_built.update(build_list(oid))

# techs: buyable upgrades on any object's command set
tech_hosts = collections.defaultdict(set)
for oid, el in objs.items():
    for c in csets.get(el.get("CommandSet"), []):
        cd = cmds.get(c)
        if cd and cd["type"] in ("PLAYER_UPGRADE", "OBJECT_UPGRADE"):
            for u in cd["upg"]:
                if u in upg and upg[u]["cost"] > 0:
                    tech_hosts[u].add((oid, cd["type"]))
techs = set(tech_hosts)

units = {}
for fac, plist in PRODUCERS.items():
    for p in plist:
        for o in build_list(p):
            el = objs.get(o)
            if el is None:
                units.setdefault(o, dict(faction=fac, producers=set(), missing=True))["producers"].add(p)
                continue
            if "STRUCTURE" in kindof(el) and not (kindof(el) & {"VEHICLE", "INFANTRY", "AIRCRAFT"}):
                continue
            units.setdefault(o, dict(faction=fac, producers=set()))["producers"].add(p)
    for o in EXTRA[fac]:
        units.setdefault(o, dict(faction=fac, producers={"(crawler delivery power)"}))


def root(oid):
    r = re.sub(r"^FSC_", "", oid)
    r = re.sub(r"(Squad|_EP1|_Deployed.*|_Structure.*|_Transforming.*)$", "", r)
    return r


def walk(oid):
    seen = set(); q = [("GameObject", oid)]; ups = collections.defaultdict(set)
    r = root(oid)
    while q:
        t, i = q.pop()
        if (t, i) in seen:
            continue
        seen.add((t, i))
        el = by[t].get(i)
        if el is None:
            continue
        for cx, tk in tokens(el, ctx=True):
            if tk in upg:
                ups[tk].add(f"{t}:{i} [{cx}]")
            elif tk in by["WeaponTemplate"]:
                q.append(("WeaponTemplate", tk))
            elif tk in by["ObjectCreationList"] and t != "SpecialPowerTemplate":
                q.append(("ObjectCreationList", tk))
            elif tk in by["SpecialPowerTemplate"] and t == "GameObject":
                q.append(("SpecialPowerTemplate", tk))
            elif tk in objs and tk != oid and t != "SpecialPowerTemplate":
                tel = objs[tk]
                own = root(tk).startswith(r) or r.startswith(root(tk))
                if tk in all_built and not own:
                    continue
                if "STRUCTURE" in kindof(tel) and not own:
                    continue
                if tk in ("AlienMothership",) or ("PLAYER_SPELLBOOK" in str(kindof(tel))) or "SpellBook" in tk:
                    continue
                q.append(("GameObject", tk))
    return ups


out = {"edition": ed, "techs": {}, "units": {}}
for u in sorted(techs):
    out["techs"][u] = dict(upg[u], hosts=sorted({h for h, _ in tech_hosts[u]}), kind=sorted({k for _, k in tech_hosts[u]}))
for u, meta in sorted(units.items()):
    if meta.get("missing"):
        out["units"][u] = dict(faction=meta["faction"], missing=True, producers=sorted(meta["producers"]))
        continue
    ups = walk(u)
    el = objs[u]
    out["units"][u] = dict(faction=meta["faction"], producers=sorted(meta["producers"]),
        kindof=sorted(kindof(el) & {"INFANTRY", "VEHICLE", "AIRCRAFT", "HARVESTER", "HUGE_VEHICLE", "MCV"}),
        cost=el.get("BuildCost"), name=(el.findtext("{uri:ea.com:eala:asset}DisplayName") or ""),
        techs={k: sorted(v)[:8] for k, v in ups.items() if k in techs},
        other_upgrades=sorted(k for k in ups if k not in techs), src=db[("GameObject", u)][1])
json.dump(out, open(f"coverage_{ed}.json", "w"), indent=1)
print(len(techs), "techs;", len(units), "units")
