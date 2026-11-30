#!/usr/bin/env python
"""Build _Balance/Unit_Stats.xlsx: every unit with its stats, read from the Firestorm / FSC_ data.

Survey only: literal values (or resolved inherited values). Nothing here is a proposal.
Usage:  python build_unit_stats.py [output.xlsx]
Needs:  openpyxl (pip install openpyxl)

Sources (see _Balance/matrix.md):
  native   Firestorm Unpacked/source/streams/StableGameplay (1.11.12) overlaid by the 1.12 declarations in
           _Build/inputs/firestorm-112-source.pkl
  imported _Build/source/assets  (FSC_ ids)
"""
import glob
import os
import pickle
import re
import sys
import collections
import xml.etree.ElementTree as ET

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(PROJ)
sys.path.insert(0, os.path.join(PROJ, "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(PROJ), "_shared"))
from asset_paths import STABLE_GAMEPLAY  # shared asset library (TIBERIUM_NOON_ASSETS)
NATIVE = str(STABLE_GAMEPLAY)
PKL = os.path.join(PROJ, "_Build", "inputs", "firestorm-112-source.pkl")
ASSETS = os.path.join(PROJ, "_Build", "source", "assets")
NS = "{uri:ea.com:eala:asset}"
WANT = {"GameObject", "WeaponTemplate", "ArmorTemplate", "UpgradeTemplate", "LogicCommand",
        "LogicCommandSet", "AttributeModifier"}
FRAME = 1.0 / 30.0  # logic frame, seconds (matrix.md section 4)


# ----------------------------------------------------------------------------------------------
# loading
# ----------------------------------------------------------------------------------------------
def tag(e):
    return e.tag.split("}")[-1]


def decls(root):
    kids = list(root) if tag(root) == "AssetDeclaration" else [root]
    for e in kids:
        if e.get("id"):
            yield tag(e), e.get("id"), e


def load():
    nat, imp = {}, {}
    for typ in WANT:
        for f in glob.glob(os.path.join(NATIVE, typ, "*.xml")):
            for t, i, e in decls(ET.parse(f).getroot()):
                nat[(t, i)] = e
    with open(PKL, "rb") as fh:
        pk = pickle.load(fh)
    for k, b in pk.items():
        if k.split(":", 1)[0] in WANT:
            for t, i, e in decls(ET.fromstring(b if isinstance(b, bytes) else b.encode("utf8"))):
                nat[(t, i)] = e
    for f in glob.glob(os.path.join(ASSETS, "*.xml")):
        if os.path.basename(f).split("_", 1)[0] in WANT:
            for t, i, e in decls(ET.parse(f).getroot()):
                imp[(t, i)] = e
    return nat, imp


NAT, IMP = load()


def get(typ, ident, origin):
    """Resolve a reference: imported content sees imported first, then native."""
    if origin == "Imported" and (typ, ident) in IMP:
        return IMP[(typ, ident)]
    return NAT.get((typ, ident))


# ----------------------------------------------------------------------------------------------
# parsing helpers
# ----------------------------------------------------------------------------------------------
def pct(s):
    if s is None or s == "":
        return None
    s = s.strip()
    try:
        return round(float(s[:-1]), 4) if s.endswith("%") else round(float(s) * 100, 4)
    except ValueError:
        return None


def num(s):
    if s is None or s == "":
        return None
    s = s.strip()
    s = s[:-1] if s[-1:] in ("s", "d") else s
    try:
        v = float(s)
        return int(v) if v == int(v) else v
    except ValueError:
        return None


def rng(e):
    """MinSeconds/MaxSeconds element -> (avg seconds, min, max)."""
    if e is None:
        return None, None, None
    a, b = num(e.get("MinSeconds")), num(e.get("MaxSeconds"))
    if a is None or b is None:
        return None, None, None
    return (a + b) / 2.0, a, b


def filt_text(f):
    if f is None:
        return ""
    inc, exc, rule = f.get("Include", ""), f.get("Exclude", ""), f.get("Rule", "")
    bits = []
    if inc:
        bits.append("Include=" + inc)
    if exc:
        bits.append("Exclude=" + exc)
    if f.get("Relationship"):
        bits.append("Rel=" + f.get("Relationship"))
    if not bits:
        return "all targets"
    return " ".join(bits) + (" (" + rule + ")" if rule else "")


# ----------------------------------------------------------------------------------------------
# weapons
# ----------------------------------------------------------------------------------------------
DMG_NUGGETS = ("DamageNugget", "DamageAndSpawnNugget")
UNRESOLVED_NUGGETS = {"DamageContainedNugget": "damage to garrisoned/contained units (excluded from damage and DPS)",
                      "ActivateLaserNugget": "laser (damage tick rate unknown)",
                      "ActivateStreamNugget": "stream (damage tick rate unknown)",
                      "ActivateLinearDamageNugget": "linear damage (sweep tick rate unknown)",
                      "SpawnAndFireWeaponNugget": "spawned weapon", "WeaponOCLNugget": "OCL spawn",
                      "ParalyzeNugget": "paralyze", "AttributeModifierNugget": "attribute modifier"}
_wcache = {}


def collect_nuggets(wid, origin, depth, seen, flags):
    """All damage nuggets reachable from weapon template `wid` (through projectile warheads)."""
    out = []
    w = get("WeaponTemplate", wid, origin)
    if w is None or depth > 5 or wid in seen:
        if w is None:
            flags.add("missing template " + wid)
        return out
    seen = seen | {wid}
    for ng in w.iter():
        t = tag(ng)
        if t in DMG_NUGGETS:
            scal = []
            for sd in ng.iter():
                if tag(sd) == "DamageScalarDetails":
                    f = None
                    for c in sd:
                        if tag(c) == "Filter":
                            f = c
                    scal.append((filt_text(f), pct(sd.get("Scalar")), (f.get("Include", "") if f is not None else ""),
                                 (f.get("Exclude", "") if f is not None else "")))
            out.append({"nugget": t, "damage": num(ng.get("Damage")), "radius": num(ng.get("Radius")),
                        "dtype": ng.get("DamageType"), "scalars": scal, "from": wid,
                        "delay": num(ng.get("DelayTimeSeconds"))})
        elif t == "ProjectileNugget" and ng.get("WarheadTemplate"):
            out += collect_nuggets(ng.get("WarheadTemplate"), origin, depth + 1, seen, flags)
        elif t in UNRESOLVED_NUGGETS:
            flags.add(UNRESOLVED_NUGGETS[t])
    return out


def weapon_info(wid, origin):
    key = (wid, origin)
    if key in _wcache:
        return _wcache[key]
    w = get("WeaponTemplate", wid, origin)
    if w is None:
        _wcache[key] = None
        return None
    flags = set()
    nuggets = collect_nuggets(wid, origin, 0, frozenset(), flags)
    clip = num(w.get("ClipSize")) or 0
    reload_avg = reload_min = reload_max = fd_avg = pre_avg = None
    for c in w:
        if tag(c) == "ClipReloadTime":
            reload_avg, reload_min, reload_max = rng(c)
        elif tag(c) == "FiringDuration":
            fd_avg = rng(c)[0]
        elif tag(c) == "PreAttackDelay":
            pre_avg = rng(c)[0]
    am = w.get("AntiMask", "") or ""
    air = "ANTI_AIRBORNE_VEHICLE" in am or "ANTI_AIRBORNE_INFANTRY" in am
    ground = "ANTI_GROUND" in am
    # DPS (matrix.md section 4): (sum nugget damage x clip) / (clip x FiringDuration + ClipReloadTime);
    # ClipSize 0 -> shot interval = FiringDuration. Intervals floored at one logic frame.
    total = sum(n["damage"] for n in nuggets if n["damage"] is not None)
    fd = fd_avg or 0.0
    cycle = None
    shots = None
    if clip >= 1:
        cycle = clip * max(fd, 0.0) + (reload_avg or 0.0)
        shots = clip
        if cycle < FRAME * clip:
            cycle = FRAME * clip
        if reload_avg is None and fd_avg is None:
            cycle = None
    elif clip == 0 and fd_avg is not None:
        cycle = max(fd, FRAME)
        shots = 1
    dps = round(total * shots / cycle, 2) if (cycle and total) else None
    info = {"id": wid, "attack_range": num(w.get("AttackRange")), "min_range": num(w.get("MinimumAttackRange")),
            "clip": clip, "reload_ms": round(reload_avg * 1000) if reload_avg is not None else None,
            "reload_min_ms": round(reload_min * 1000) if reload_min is not None else None,
            "reload_max_ms": round(reload_max * 1000) if reload_max is not None else None,
            "fd_ms": round(fd_avg * 1000) if fd_avg is not None else None,
            "pre_ms": round(pre_avg * 1000) if pre_avg is not None else None,
            "air": air, "ground": ground, "antimask": am, "nuggets": nuggets, "flags": flags,
            "total": total if nuggets else None, "dps": dps,
            "dtypes": "+".join(dict.fromkeys(n["dtype"] for n in nuggets if n["dtype"])),
            "radius": max([n["radius"] or 0 for n in nuggets], default=None) if nuggets else None}
    # anti-air bonus: scalar >100% whose filter includes AIRCRAFT
    aa = []
    for n in nuggets:
        for txt, sc, inc, exc in n["scalars"]:
            if sc and "AIRCRAFT" in inc and not exc:
                aa.append(sc)
    info["aa_bonus"] = max(aa) if aa else None
    _wcache[key] = info
    return info


# ----------------------------------------------------------------------------------------------
# objects
# ----------------------------------------------------------------------------------------------
def objects():
    objs = {}
    for origin, src in (("Native", NAT), ("Imported", IMP)):
        for (t, i), e in src.items():
            if t == "GameObject":
                objs[(origin, i)] = e
    return objs


OBJS = objects()
LOWER = collections.defaultdict(list)
for (o, i) in OBJS:
    LOWER[i.lower()].append((o, i))


def resolve_obj(name, prefer):
    c = LOWER.get(name.lower(), [])
    for k in c:
        if k[0] == prefer:
            return k
    return c[0] if c else None


# production: command -> object, command set -> commands, object -> commandset -> producing buildings
CMD_OBJ, CMD_UPG = {}, {}
for src in (NAT, IMP):
    for (t, i), e in src.items():
        if t == "LogicCommand":
            for c in e:
                if tag(c) == "Object" and c.text:
                    CMD_OBJ[i] = c.text.strip()
                if tag(c) == "Upgrade" and c.text:
                    CMD_UPG[i] = c.text.strip()
SETS = {}
for src in (NAT, IMP):
    for (t, i), e in src.items():
        if t == "LogicCommandSet":
            SETS[i] = [c.text.strip() for c in e if tag(c) == "Cmd" and c.text]
for cs in SETS.values():
    for c in cs:
        if c not in CMD_OBJ:
            m = re.match(r"Command_(?:FSC_)?Construct_?(.+)$", c)
            if m:
                CMD_OBJ[c] = m.group(1)  # naming convention; the stock command files are not in the recovered data

PRODUCERS = collections.defaultdict(set)   # lowercase produced-object id -> producing object ids
UPG_PRODUCERS = collections.defaultdict(set)
for (o, i), e in OBJS.items():
    for c in SETS.get(e.get("CommandSet"), []):
        if c in CMD_OBJ:
            PRODUCERS[CMD_OBJ[c].lower()].add(i)
        if c in CMD_UPG:
            UPG_PRODUCERS[CMD_UPG[c]].add(i)


def kindof(e):
    return set((e.get("KindOf") or "").split())


def body_health(e):
    for b in e:
        if tag(b) == "Body":
            for x in b:
                if x.get("MaxHealth") is not None:
                    return num(x.get("MaxHealth"))
    return None


def weapon_slots(e):
    """[(slot id, turret?, [(template, objectstatus, upgrade)])] from the WeaponSet declarations."""
    slots = collections.OrderedDict()
    for ws in e.iter():
        if tag(ws).startswith("WeaponSlot"):
            sid = ws.get("ID") or "?"
            lst = slots.setdefault(sid, {"turret": "Turret" in tag(ws), "w": []})
            for w in ws:
                if tag(w) == "Weapon" and w.get("Template"):
                    lst["w"].append((w.get("Template"), (w.get("ObjectStatus") or "").strip(),
                                     (w.get("Upgrade") or "").strip()))
    return slots


def is_candidate(origin, i, e):
    k = kindof(e)
    if re.search(r"(Debris|Veteran|PVEGameMode|Projectile|Dummy)", i):
        return False
    cost = num(e.get("BuildCost")) or 0
    if cost <= 0:
        return False
    if not ({"VEHICLE", "INFANTRY", "AIRCRAFT", "STRUCTURE"} & k):
        return False
    produced = i.lower() in PRODUCERS
    side = e.get("Side", "")
    if side not in ("GDI", "NOD", "Alien"):
        return False
    if "STRUCTURE" in k:
        # structures only when they are defenses (armed)
        return produced and any(w["w"] for w in weapon_slots(e).values())
    return produced or origin == "Imported"


def classify(i, e):
    k = kindof(e)
    if "STRUCTURE" in k:
        return "Defense"
    if "Crawler" in i:
        return "Crawler"
    if "HARVESTER" in k:
        return "Harvester"
    if "AIRCRAFT" in k:
        base = "Aircraft"
    elif "INFANTRY" in k:
        base = "Infantry"
    else:
        base = "Vehicle"
    if "EPIC" in i.upper() or "HUGE_VEHICLE" in k:
        return "Epic " + base.lower()
    return base


def display_name(e):
    for c in e:
        if tag(c) == "DisplayName" and c.text:
            return re.sub(r"^[A-Za-z]+:", "", c.text.strip())
    return ""


FACTION = {"GDI": "GDI", "NOD": "Nod", "Alien": "Scrin"}


# armor ------------------------------------------------------------------------------------------
def armor_info(name, origin):
    a = get("ArmorTemplate", name, origin)
    if a is None:
        return None
    rows = {r.get("Damage"): pct(r.get("Percent")) for r in a if tag(r) == "Armor"}
    return {"id": name, "default": pct(a.get("Default")), "scalar": pct(a.get("DamageScalar")),
            "side": pct(a.get("SideDamageScalar")), "rear": pct(a.get("RearDamageScalar")),
            "flanked": pct(a.get("FlankedPenalty")), "rows": rows}


def unit_row(origin, i, e):
    k = kindof(e)
    side = e.get("Side", "")
    arm_sets = [(x.get("Armor"), x.get("Conditions") or "") for x in e if tag(x) == "ArmorSet"]
    base_arm = next((a for a, c in arm_sets if not c), arm_sets[0][0] if arm_sets else None)
    alt_arm = "; ".join(f"{a} [{c}]" for a, c in arm_sets if c)
    speed = None
    for x in e:
        if tag(x) == "LocomotorSet" and (x.get("Condition") in (None, "", "NORMAL")):
            speed = num(x.get("Speed"))
            break
    vis = shroud = None
    for x in e:
        if tag(x) == "VisionInfo":
            vis, shroud = num(x.get("VisionRange")), num(x.get("ShroudClearingRange"))
    prods = sorted(p for p in PRODUCERS.get(i.lower(), []) if "PVEGameMode" not in p)
    return {"origin": origin, "faction": FACTION.get(side, side), "id": i, "name": display_name(e),
            "class": classify(i, e), "health": body_health(e), "cost": num(e.get("BuildCost")),
            "time": num(e.get("BuildTime")), "speed": speed, "vision": vis, "shroud": shroud,
            "armor": base_arm, "alt_armor": alt_arm, "producers": ", ".join(prods),
            "kindof": " ".join(sorted(k)), "elem": e}


def build_units():
    units = []
    for (origin, i), e in sorted(OBJS.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        if is_candidate(origin, i, e):
            units.append(unit_row(origin, i, e))
    return units


# ----------------------------------------------------------------------------------------------
# upgrades
# ----------------------------------------------------------------------------------------------
def modifier_text(mid, origin):
    m = get("AttributeModifier", mid, origin)
    if m is None:
        return mid + " (missing)"
    bits = [f"{x.get('Type')} {x.get('Value')}" for x in m if tag(x) == "Modifier"]
    return f"{', '.join(bits)}  [{mid}]"


def build_upgrades(units):
    eff = collections.defaultdict(lambda: {"units": set(), "effects": []})
    for u in units:
        e, origin = u["elem"], u["origin"]
        for x in e.iter():
            t = tag(x)
            trig = [t_ for c in x if tag(c) == "TriggeredBy" and c.text and not c.text.startswith("Asset not found") for t_ in c.text.split()]
            if not trig:
                continue
            if t == "AttributeModifierUpgrade" and x.get("AttributeModifier"):
                text = modifier_text(x.get("AttributeModifier"), origin)
            elif t == "ArmorUpgrade":
                text = "armor set flag " + (x.get("ArmorSetFlag") or "?") + " (see Armor alt column)"
            elif t == "StatusBitsUpgrade" and "WEAPON_UPGRADED" in (x.get("StatusToSet") or ""):
                text = "weapon variant status " + x.get("StatusToSet") + " (see Weapons sheet condition)"
            elif t == "LocomotorSetUpgrade":
                text = "locomotor set change"
            elif t == "CommandSetUpgrade":
                text = "command set change"
            else:
                continue
            for up in trig:
                rec = eff[up]
                rec["units"].add(u["id"])
                if text not in rec["effects"]:
                    rec["effects"].append(text)
    rows = []
    for up, rec in sorted(eff.items()):
        orig = "Imported" if ("UpgradeTemplate", up) in IMP else "Native"
        ut = get("UpgradeTemplate", up, orig)
        rows.append({"upgrade": up, "origin": orig,
                     "name": re.sub(r"^[A-Za-z]+:", "", ut.get("DisplayName") or "") if ut is not None else "",
                     "type": ut.get("Type") if ut is not None else "",
                     "cost": num(ut.get("BuildCost")) if ut is not None else None,
                     "time": num(ut.get("BuildTime")) if ut is not None else None,
                     "producer": ", ".join(sorted(UPG_PRODUCERS.get(up, []))),
                     "units": ", ".join(sorted(rec["units"])), "n": len(rec["units"]),
                     "effects": " | ".join(rec["effects"])})
    return rows


# ----------------------------------------------------------------------------------------------
# workbook
# ----------------------------------------------------------------------------------------------
FONT = Font(name="Arial", size=10)
HFONT = Font(name="Arial", size=10, bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="305496")


def write_sheet(ws, headers, rows, widths=None, wrap_cols=()):
    ws.append(headers)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font, c.fill = HFONT, HFILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = FONT
            if c.column in wrap_cols:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    for idx, h in enumerate(headers, 1):
        w = (widths or {}).get(h)
        if w is None:
            longest = max([len(str(h))] + [len(str(r[idx - 1])) for r in rows[:300] if idx - 1 < len(r) and r[idx - 1] is not None])
            w = min(max(9, longest + 2), 46)
        ws.column_dimensions[get_column_letter(idx)].width = w
    ws.freeze_panes = "E2" if len(headers) > 5 else "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.row_dimensions[1].height = 32


def main(out):
    units = build_units()
    # armor templates actually in play
    armors = collections.OrderedDict()
    for (t, i), e in list(NAT.items()) + list(IMP.items()):
        if t == "ArmorTemplate":
            armors[("Imported" if (t, i) in IMP else "Native", i)] = e
    dmg_types = ["CANNON", "ROCKET", "GRENADE", "GUN", "SNIPER", "LASER", "BLAST", "FLAME", "TIBERIUM", "MINE"]
    extra = sorted({r.get("Damage") for e in armors.values() for r in e if tag(r) == "Armor"} - set(dmg_types))
    dmg_types += extra

    # ---- weapons per unit
    unit_weapons = {}
    wrows = []
    max_slots = 0
    for u in units:
        slots = weapon_slots(u["elem"])
        base = []
        for sid, s in slots.items():
            entries = s["w"]
            for (tpl, status, upg) in entries:
                info = weapon_info(tpl, u["origin"])
                cond = " ".join(x for x in (("status " + status) if status else "", ("upgrade " + upg) if upg else "") if x)
                dummy = "_Dummy" in tpl
                if not cond and not dummy and info is not None and not any(b[0] == sid for b in base):
                    base.append((sid, tpl, info, s["turret"]))
                nugs = info["nuggets"] if info else []
                if not nugs:
                    wrows.append([u["id"], u["origin"], u["faction"], sid, "yes" if s["turret"] else "no", tpl, cond or "base",
                                  "yes" if dummy else "", None, None, None, None, None,
                                  info["attack_range"] if info else None, info["min_range"] if info else None,
                                  info["reload_ms"] if info else None, info["clip"] if info else None,
                                  info["fd_ms"] if info else None, None, None, None, None, "",
                                  ("template not found" if info is None else "no damage nugget resolved; " + "; ".join(sorted(info["flags"])))])
                for n in nugs:
                    dps = None
                    if info["total"] and n["damage"] is not None and info["dps"]:
                        dps = round(info["dps"] * n["damage"] / info["total"], 2)
                    scal = "; ".join(f"{sc:g}% vs {txt}" for txt, sc, _i, _e in n["scalars"] if sc is not None)
                    wrows.append([u["id"], u["origin"], u["faction"], sid, "yes" if s["turret"] else "no", tpl, cond or "base",
                                  "yes" if dummy else "", n["from"], n["dtype"], n["damage"], n["radius"], n["nugget"],
                                  info["attack_range"], info["min_range"], info["reload_ms"], info["clip"], info["fd_ms"],
                                  dps, "yes" if info["air"] else "no", "yes" if info["ground"] else "no",
                                  info["aa_bonus"], scal,
                                  "; ".join(sorted(info["flags"]))])
        unit_weapons[u["id"] + "|" + u["origin"]] = base
        max_slots = max(max_slots, len(base))

    # ---- Units sheet
    h = ["Origin", "Faction", "Id", "Display name", "Class", "Health", "Build cost", "Build time (s)", "Speed",
         "Vision", "Shroud clearing", "Armor template", "Armor alt (conditional)", "Producer building(s)",
         "Tech prerequisites"]
    h += [d + " % taken" for d in dmg_types] + ["Side dmg scalar %", "Rear dmg scalar %", "Armor DamageScalar %"]
    wh = ["template", "damage type", "damage/shot", "splash radius", "min range", "max range", "reload ms", "clip",
          "DPS", "anti-air bonus %", "hits air", "hits ground"]
    for n in range(1, max_slots + 1):
        h += [f"W{n} {x}" for x in wh]
    h += ["Notes"]
    rows = []
    armor_users = collections.defaultdict(list)
    for u in units:
        ai = armor_info(u["armor"], u["origin"]) if u["armor"] else None
        if u["armor"]:
            armor_users[u["armor"]].append(u["id"])
        r = [u["origin"], u["faction"], u["id"], u["name"], u["class"], u["health"], u["cost"], u["time"], u["speed"],
             u["vision"], u["shroud"], u["armor"], u["alt_armor"], u["producers"], None]
        for d in dmg_types:
            if ai is None:
                r.append(None)
            else:
                r.append(ai["rows"].get(d, ai["default"]))
        r += [ai["side"] if ai else None, ai["rear"] if ai else None, ai["scalar"] if ai else None]
        base = unit_weapons[u["id"] + "|" + u["origin"]]
        notes = []
        for n in range(max_slots):
            if n < len(base):
                sid, tpl, info, _t = base[n]
                r += [tpl, info["dtypes"], info["total"], info["radius"], info["min_range"], info["attack_range"],
                      info["reload_ms"], info["clip"], info["dps"], info["aa_bonus"],
                      "yes" if info["air"] else "no", "yes" if info["ground"] else "no"]
                if info["flags"]:
                    notes.append(f"W{n + 1}: " + "; ".join(sorted(info["flags"])))
                if info["dps"] is None:
                    notes.append(f"W{n + 1}: DPS not computed")
            else:
                r += [None] * len(wh)
        if not base:
            notes.append("no base weapon resolved")
        r.append("; ".join(notes))
        rows.append(r)

    wb = Workbook()
    ws = wb.active
    ws.title = "Units"
    write_sheet(ws, h, rows, widths={"Id": 30, "Display name": 24, "Producer building(s)": 40, "Notes": 50,
                                      "Armor alt (conditional)": 30})

    # ---- Weapons sheet
    wh2 = ["Unit id", "Origin", "Faction", "Slot", "Turret", "Weapon template", "Condition", "Dummy", "Damage source template",
           "Damage type", "Damage", "Splash radius", "Nugget kind", "Max range", "Min range", "Reload ms",
           "Clip size", "Fire pause (FiringDuration ms)", "DPS (nugget share)", "Hits air", "Hits ground",
           "Anti-air bonus %", "Bonus/penalty vs target class (scalar)", "Unresolved effects"]
    write_sheet(wb.create_sheet("Weapons"), wh2, wrows, widths={"Weapon template": 36, "Damage source template": 36,
                                                              "Bonus/penalty vs target class (scalar)": 60,
                                                              "Unresolved effects": 40, "Unit id": 30})

    # ---- Armors sheet
    ah = ["Origin", "Armor template", "Default %", "DamageScalar %", "Side scalar %", "Rear scalar %", "Flanked penalty %"]
    ah += [d + " %" for d in dmg_types] + ["Units using it (this workbook)", "Unit count"]
    arows = []
    for (o, i), e in armors.items():
        ai = armor_info(i, o)
        users = sorted(set(armor_users.get(i, [])))
        arows.append([o, i, ai["default"], ai["scalar"], ai["side"], ai["rear"], ai["flanked"]] +
                     [ai["rows"].get(d) for d in dmg_types] + [", ".join(users), len(users)])
    write_sheet(wb.create_sheet("Armors"), ah, arows, widths={"Armor template": 44, "Units using it (this workbook)": 60})

    # ---- Upgrades sheet
    uh = ["Origin", "Upgrade", "Display name", "Type", "Cost", "Build time (s)", "Producer building(s)", "Units affected (count)",
          "Effect", "Units affected"]
    urows = [[r["origin"], r["upgrade"], r["name"], r["type"], r["cost"], r["time"], r["producer"], r["n"], r["effects"],
              r["units"]] for r in build_upgrades(units)]
    write_sheet(wb.create_sheet("Upgrades"), uh, urows, widths={"Upgrade": 38, "Effect": 70, "Units affected": 70,
                                                                "Producer building(s)": 34})

    # ---- Legend
    wl = wb.create_sheet("Legend")
    lines = [
        ("Unit Stats workbook", "Survey of literal data values. No balance proposals."),
        ("Generated by", "_Balance/build_unit_stats.py"),
        ("Native source", "Firestorm Unpacked/source/streams/StableGameplay (1.11.12) overlaid by the 1.12 declarations in _Build/inputs/firestorm-112-source.pkl"),
        ("Imported source", "_Build/source/assets (FSC_ ids). Origin column = Native or Imported."),
        ("Unit selection", "GameObjects with Side GDI/Nod/Alien, BuildCost > 0, KindOf VEHICLE/INFANTRY/AIRCRAFT, produced by a command set (native) or imported by the addon; structures only when armed (defenses). Excludes debris, veteran/projectile/dummy variants and PVEGameMode duplicates."),
        ("Resolved values", "Armor % = row for the damage type, else the template Default. Weapon values come from the WeaponTemplate; damage is summed over DamageNugget / DamageAndSpawnNugget in the template and in projectile warhead templates (up to depth 5)."),
        ("DPS", "(sum of nugget damage x ClipSize) / (ClipSize x FiringDuration + ClipReloadTime); ClipSize 0 -> shot interval = FiringDuration. Min/max seconds ranges use their average. Intervals floored to one logic frame (1/30 s). Splash is not multiplied by targets; scalars (vs vehicle/infantry, etc.) are NOT applied to DPS. DPS is per weapon slot and base variant."),
        ("Damage / shot", "Sum of nugget damages per shot before target scalars and armor."),
        ("Anti-air bonus %", "Largest scalar > 100% whose DamageScalarDetails filter includes AIRCRAFT."),
        ("Base weapon", "Units sheet shows the variant with no ObjectStatus/Upgrade condition, per slot. Conditioned variants (e.g. railgun loadout, WEAPON_UPGRADED_xx) are rows in Weapons, column Condition. _Dummy templates are marked."),
        ("Fully-upgraded values", "Not computed: stacking order and which player upgrades are active cannot be resolved from data alone. Upgrade effects (modifier type and value) are listed on the Upgrades sheet; weapon-set upgrades appear as conditioned rows on Weapons."),
        ("Blank", "Value not present in the data or not resolvable; never guessed."),
        ("Display name", "The DisplayName key with its Name: prefix removed. The string table (CSF) is not in the recovered data, so in-game text is not shown."),
        ("Producer building(s)", "Buildings whose command set lists the construct command. Stock Tiberium Wars construct commands are not in the recovered data; where a command is missing its object is inferred from the command name (Command_Construct<Id>). Prerequisites cannot be shown."),
        ("Tech prerequisites", "BLANK for all units: prerequisites are defined in the stock Tiberium Wars command/object data, which the recovered streams do not contain."),
        ("Known gaps", "Laser, stream and linear-damage (sweep) nuggets: damage per tick/duration unknown; weapon row notes say so. Weapons with no resolved nugget have blank damage. DamageContainedNugget (damage to garrisoned units) is excluded. Attribute-modifier nuggets, spawned weapons and OCL spawns are not valued. Vision/shroud come from VisionInfo; speed from LocomotorSet NORMAL (not LocomotorTemplate)."),
    ]
    write_sheet(wl, ["Topic", "Note"], [list(x) for x in lines], widths={"Topic": 26, "Note": 150}, wrap_cols=(2,))
    wl.freeze_panes = "A2"
    wb.save(out)
    print("units:", len(units), "slots:", max_slots, "weapon rows:", len(wrows), "->", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "Unit_Stats.xlsx"))
