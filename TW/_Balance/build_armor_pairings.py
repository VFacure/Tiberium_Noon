#!/usr/bin/env python
"""Build _Balance/Armor_Pairings.xlsx: imported units beside their closest native counterpart, armor by armor.

Survey only: literal data values. No proposals. Reuses the loaders in build_unit_stats.py (read-only import).
Usage:  python -I build_armor_pairings.py [output.xlsx]
"""
import os
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_unit_stats as B  # noqa: E402  (loads native + imported data at import time)

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

FN = "Arial"
FONT = Font(name=FN, size=10)
GREY = Font(name=FN, size=10, italic=True, color="808080")
BOLD = Font(name=FN, size=10, bold=True)
HFONT = Font(name=FN, size=10, bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="3B4A5A")
DIFF_FILL = PatternFill("solid", fgColor="FCE4D6")
ONESIDE_FILL = PatternFill("solid", fgColor="FFF2CC")

TYPES = ["CANNON", "ROCKET", "GRENADE", "GUN", "SNIPER", "FLAME", "LASER", "BLAST", "PIERCE", "FORCE",
         "REFLECTED", "TIBERIUM", "MINE"]

# (imported key) -> (native id, confidence, logic).  Imported key = id. Native id None = no counterpart.
# Same-id objects (imported copy of a native object) are resolved automatically and need no entry.
P = {
    # ---- GDI infantry
    "FSC_GDIZoneEnforcerSquad": ("GDIZoneTrooperSquad", "High", "Zone infantry, same barracks tier: the owner's named pair. Alt native: Zone Defender / Zone Raider."),
    "FSC_GDIZoneLancerSquad": ("GDIZoneDefenderSquad", "Medium", "Heavier Zone infantry with a special-effect weapon (native Zone Defender sonic, imported Lancer laser/CANNON). Alt: Zone Trooper."),
    # ---- GDI vehicles
    "FSC_GDIAAScout": ("GDIFalcon", "Medium", "Light hover scout with an air-capable weapon. Alt: Pitbull."),
    "FSC_GDIBulldog": ("GDIPitbull", "Medium", "Light vehicle on GenericLightVehicleArmor, air-capable weapon, similar tier. Alt: Wolverine."),
    "FSC_GDIHunterTank": ("GDIPredator", "High", "Main battle tank class, CANNON gun, GenericVehicleArmor."),
    "FSC_GDISheppardTank": ("GDIPredator", "High", "Main battle tank class, CANNON gun, same price tier."),
    "FSC_GDITitan_EP1": ("GDITitan", "High", "Same walker line (Titan)."),
    "FSC_GDIJuggernaught_EP1": ("GDIJuggernaught", "High", "Same walker line (Juggernaut), artillery weapon."),
    "FSC_GDIColossus": ("GDIJuggernaught", "Medium", "Heavy walker tier (price 3,000 vs 2,500)."),
    "FSC_GDIMastodon": ("GDIMammoth", "Medium", "Super-heavy walker; closest native heavy tank is the Mammoth Tank."),
    "FSC_GDIMammothTank_EP1": ("GDIMammoth", "High", "Same Mammoth Tank line."),
    "FSC_GDIMammothMKIV": ("GDIMammothMK2", "High", "Epic Mammoth line (native Mk2)."),
    "FSC_GDIPaladinTank": ("GDIMammoth", "Medium", "Heavy railgun tank at about the Mammoth price (2,700). Alt: Juggernaut."),
    "FSC_GDIRhino": ("GDIJuggernaught", "Low", "No base weapon resolved (deploy artillery); closest by price/class only."),
    "FSC_GDIShockwave": ("GDISonicTank", "High", "Sonic hover tank (native Sonic Tank uses the Zone Shatterer weapon template)."),
    "FSC_GDIZoneShatterer": ("GDISonicTank", "High", "Sonic hover tank; native Sonic Tank uses GDIZoneShattererShockWaveCannon."),
    "FSC_GDIThunderhead": ("GDISandstorm", "Medium", "Heavy hover tank; closest native hover (Sandstorm, 1,500)."),
    "FSC_GDIWolf": ("GDIWolverine", "Low", "No base weapon resolved; light/medium tank by price only. Alt: APC."),
    # ---- GDI aircraft
    "FSC_GDIHurricane": ("GDIHammerhead", "Medium", "Gun aircraft at the same price tier (1,500)."),
    "FSC_GDIOrca_EP1": ("GDIOrca", "High", "Same Orca line."),
    "FSC_GDIPaladin": ("GDIFireHawk", "Medium", "Laser/air-capable aircraft at the same price (1,800)."),
    "FSC_GDIHammerhead_EP1": ("GDIHammerhead", "Medium", "Same Hammerhead line, but imported is a heavy aircraft (3,000 vs 1,500)."),
    "FSC_GDIArcus": ("GDIKodiak", "High", "Epic aircraft (limited epic) vs native epic aircraft."),
    # ---- GDI defenses
    "FSC_GDIArbalest": ("GDIRippleRocketBattery", "Medium", "Advanced long-range defense vs native top-tier artillery defense (3,500)."),
    "FSC_GDIArbiter": ("GDIRippleRocketBattery", "Medium", "Seismic artillery defense vs native artillery defense."),
    "FSC_GDIAvalanche": ("GDIRippleRocketBattery", "Medium", "Artillery defense (range 1,000) vs native artillery defense."),
    # ---- Nod infantry
    "FSC_NODEnlightenedSquad": ("NODCyborgInfantrySquad", "Medium", "Cyborg infantry on NODHeavyCyborgArmor vs native cyborg line."),
    "FSC_NODTemplarSquad": ("NODMilitantSquad", "Medium", "Basic rifle-tier Nod infantry (300 per squad). Alt: Black Hand."),
    "FSC_NODHighConfessor": ("NODConfessorSquad", "Medium", "Confessor line (support caster)."),
    "FSC_NODCyborgCommando_EP1": ("NODCyborgCommando", "High", "Same Cyborg Commando line."),
    "NODReaperSquad": ("NODReaper", "Same id", "Imported squad of the stock Reaper vs the native Reaper object (same line)."),
    # ---- Nod vehicles
    "FSC_NODDevilsTongue": ("MutantDevilsTongue", "High", "Same Devil's Tongue line (native copy is on the GDI/mutant list)."),
    "FSC_NODFlameTank_EP1": ("NODFlameTank", "High", "Same Flame Tank line."),
    "FSC_NODRaiderTank_EP1": ("NODRaiderTank", "High", "Same Raider/Scorpion tank line."),
    "FSC_NODScorpionTank_EP1": ("NODRaiderTank", "Medium", "Nod main tank tier (laser, 1,200)."),
    "FSC_NODStealthTank_EP1": ("NODStealthTank", "High", "Same Stealth Tank line."),
    "FSC_NODWidow": ("NODBeamCannon", "Medium", "Laser vehicle on GenericVehicleArmor."),
    "FSC_NODCenturion": ("NODAvatar", "Medium", "Nod heavy walker."),
    "FSC_NODEiffel": ("NODAvatar", "Medium", "Nod heavy walker."),
    "FSC_NODPurifier": ("NODAvatar", "High", "Uses the Avatar laser template (NODAvatarLaser)."),
    "FSC_NODMetaUnit": ("NODRedeemer", "High", "Epic warmech; both use NODWarmechTriPointLaser1."),
    "FSC_NODMontauk": ("NODRedeemer", "Medium", "Epic Nod walker/vehicle (5,500 vs 5,000)."),
    "FSC_NODIndra": ("NODSpecterArtillery", "Low", "Long-range support vehicle (range 1,000); role differs."),
    "FSC_NODUnderminer": ("NODBeamCannon", "Low", "Laser vehicle with burrowing role; no native burrower."),
    # ---- Nod aircraft
    "FSC_NODBasilisk": ("NODBanshee", "Medium", "Nod heavy aircraft (laser) vs Banshee."),
    "FSC_NODCobra": ("NODVertigo", "Medium", "Cannon aircraft at the same price (1,600)."),
    "FSC_NODHarpy": ("NODMantis", "High", "Rocket anti-air aircraft."),
    "FSC_NODSalamander": ("NODBanshee", "Medium", "Heavy rocket aircraft."),
    "FSC_NODSiren": ("NODVertigo", "Medium", "Light bomber/laser aircraft."),
    "FSC_NODViper": ("NODVenom", "Medium", "Fast light fighter."),
    # ---- Nod defenses
    "FSC_NODFlameColumn": ("NODIncineratorTower", "High", "Flame defense."),
    "FSC_NODIgnitor": ("NODIncineratorTower", "Medium", "Heavy Nod defense vs the only armed native Nod defense."),
    "FSC_NODObeliskOfRevelation": ("NODIncineratorTower", "Medium", "Laser defense vs the only armed native Nod defense (the stock Obelisk is not in the recovered data)."),
    "FSC_NODTrebuchetBattery": ("NODIncineratorTower", "Low", "Rocket battery; no native Nod rocket defense. Cross-faction alt: GDIMissileBattery."),
    # ---- Scrin
    "FSC_AlienShardWalker": ("AlienRazorback", "Medium", "Cheapest Scrin vehicle tier (900, same price)."),
    "FSC_AlienPhantasm": ("AlienAnnihilatorTripod", "Medium", "Tier-3 Scrin vehicle (HP 7,000 vs 7,500)."),
    "FSC_AlienDominatorRavager": ("AlienEradicatorHexapod", "Medium", "Unique heavy walker vs native Scrin epic walker."),
    "FSC_AlienDemeterTank": ("AlienCorrupter", "Low", "Support tank; same HP (3,000) and price tier. Role differs."),
}
# imported ids whose objects have no native counterpart by design (reasons)
NO_PAIR = {
    "FSC_NODBunkerTruck": "Utility vehicle with no weapon; no native bunker-deploy unit.",
    "FSC_NODMantis": "Call-in light vehicle with no base weapon resolved.",
    "FSC_SupplyAirliftGDI": "Supply drop transport (price 10); no native equivalent.",
    "FSC_SupplyAirliftNOD": "Supply drop transport (price 10); no native equivalent.",
    "FSC_SupplyDepartureGDI": "Supply drop transport (price 10); no native equivalent.",
    "FSC_SupplyDepartureNOD": "Supply drop transport (price 10); no native equivalent.",
    "NODDecimatorSquad": "Stock Tiberium Wars unit imported without a Firestorm native definition.",
}
CRAWLER_NOTE = ("Crawler (structure-unit hybrid), armor FSC_GenericCrawlerArmor; Firestorm has no crawler, "
                "so there is no native counterpart.")
SKIP_VARIANT = ("_Elite", "_Heroic", "_Deployed", "_TransformingToVehicle", "_VehicleToStructure")


# ------------------------------------------------------------------------------------------------
def member_of(e):
    for x in e.iter():
        if B.tag(x) == "InitialPayload" and x.get("Name"):
            return x.get("Name"), int(x.get("Count") or 1)
    return None, 1


def find(origin_pref, oid):
    k = B.resolve_obj(oid, origin_pref)
    return k


def profile(origin, oid):
    """Resolve a unit for the comparison. Squads resolve to their member for armor and HP."""
    k = find(origin, oid)
    if k is None:
        return None
    e = B.OBJS[k]
    row = B.unit_row(k[0], k[1], e)
    squad_n, member_id, member_key = 1, None, None
    me = e
    mk = k
    if row["armor"] in (None, "NoArmor") or (row["health"] or 0) <= 1:
        mid, cnt = member_of(e)
        if mid:
            mk = B.resolve_obj(mid, k[0])
            if mk:
                me = B.OBJS[mk]
                squad_n, member_id, member_key = cnt, mid, mk
    mrow = B.unit_row(mk[0], mk[1], me)
    arm_sets = [(x.get("Armor"), x.get("Conditions") or "") for x in me if B.tag(x) == "ArmorSet"]
    base = next((a for a, c in arm_sets if not c), arm_sets[0][0] if arm_sets else None)
    alts = [(a, c) for a, c in arm_sets if c]
    # weapon damage types from the base weapon set
    dts = []
    for sid, sl in B.weapon_slots(me).items():
        for wt, st, up in sl["w"]:
            if st or up:
                continue
            wi = B.weapon_info(wt, mk[0])
            if wi and wi["dtypes"]:
                dts.append(wi["dtypes"])
    wnames = []
    for sid, sl in B.weapon_slots(me).items():
        for wt, st, up in sl["w"]:
            if not (st or up):
                wnames.append(wt)
    arm = B.armor_info(base, mk[0]) if base else None
    return {"key": k, "id": k[1], "origin": k[0], "e": e, "member": member_id, "squad_n": squad_n,
            "name": B.display_name(e) or B.display_name(me), "class": row["class"], "faction": {"ALIEN": "Scrin"}.get(row["faction"], row["faction"]),
            "hp": mrow["health"], "cost": row["cost"], "speed": mrow["speed"], "armor_id": base, "armor": arm,
            "alts": alts, "wdtypes": sorted(set("+".join(dts).split("+"))) if dts else [], "wnames": wnames}


def fnum(x):
    return str(int(x)) if isinstance(x, float) and x == int(x) else str(x)


def listed(arm, t):
    return arm is not None and t in arm["rows"]


def val(arm, t):
    if arm is None:
        return None
    if t in arm["rows"]:
        return arm["rows"][t]
    return arm["default"]


def structure_verdict(a, b):
    if a["armor"] is None or b["armor"] is None:
        return "armor unresolved"
    if a["armor_id"] == b["armor_id"]:
        return "identical template"
    ra, rb = a["armor"]["rows"], b["armor"]["rows"]
    if ra == rb and a["armor"]["default"] == b["armor"]["default"]:
        return "same rows, same values (different template name)"
    if set(ra) == set(rb):
        return "same row set, different values"
    return "different row set"


def one_sided(a, b):
    ra, rb = set(a["armor"]["rows"]) if a["armor"] else set(), set(b["armor"]["rows"]) if b["armor"] else set()
    only_a = sorted(ra - rb)
    only_b = sorted(rb - ra)
    if not only_a and not only_b:
        return "yes", ""
    parts = []
    if only_a:
        parts.append("imported only: " + ", ".join(only_a))
    if only_b:
        parts.append("native only: " + ", ".join(only_b))
    return "no", "; ".join(parts)


def other_rows(arm):
    if arm is None:
        return {}
    return {k: v for k, v in arm["rows"].items() if k not in TYPES}


def fmt_other(d):
    return ", ".join(f"{k} {v}" for k, v in sorted(d.items()))


def style_header(ws, row=1):
    for c in ws[row]:
        c.font, c.fill = HFONT, HFILL
        c.alignment = Alignment(wrap_text=True, vertical="center")


def finish(ws, widths, freeze, hdr_row=1):
    for idx, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    ws.freeze_panes = freeze
    ws.auto_filter.ref = f"A{hdr_row}:{get_column_letter(ws.max_column)}{ws.max_row}"
    ws.row_dimensions[hdr_row].height = 34


# ------------------------------------------------------------------------------------------------
def selected_imported():
    """Imported-origin candidate units, Scrin included (the builder compared Side case-sensitively)."""
    out = []
    for (origin, i), e in sorted(B.OBJS.items()):
        if origin != "Imported":
            continue
        if (e.get("Side") or "").upper() not in ("GDI", "NOD", "ALIEN"):
            continue
        if B.re.search(r"(Debris|Veteran|PVEGameMode|Projectile|Dummy)", i):
            continue
        k = B.kindof(e)
        cost = B.num(e.get("BuildCost")) or 0
        if cost <= 0 or not ({"VEHICLE", "INFANTRY", "AIRCRAFT", "STRUCTURE"} & k):
            continue
        if "STRUCTURE" in k:
            if not (i.lower() in B.PRODUCERS and any(w["w"] for w in B.weapon_slots(e).values())):
                continue
        out.append(i)
    return out


def main(out):
    ids = selected_imported()
    members_to_skip = set()
    for i in ids:
        e = B.OBJS[("Imported", i)]
        if i.endswith("Squad"):
            m, _ = member_of(e)
            if m:
                members_to_skip.add(m)
    pair_rows, gap_rows, variant_rows, unresolved = [], [], [], []
    used_types = set()
    pairs = []
    for i in ids:
        e = B.OBJS[("Imported", i)]
        if any(s in i for s in SKIP_VARIANT):
            variant_rows.append(i)
            continue
        if i in members_to_skip:
            continue  # the squad row carries the member
        fsc = i.startswith("FSC_")
        imp = profile("Imported", i)
        if imp is None:
            unresolved.append((i, "object not found"))
            continue
        if "Crawler" in i:
            gap_rows.append((i, imp, None, "No counterpart", CRAWLER_NOTE))
            continue
        if i in NO_PAIR and i not in P:
            gap_rows.append((i, imp, None, "No counterpart", NO_PAIR[i]))
            continue
        native = None
        conf = logic = None
        if i in P:
            nid, conf, logic = P[i]
            native = profile("Native", nid) if ("Native", nid) in B.OBJS or B.resolve_obj(nid, "Native") else None
            if native and native["origin"] != "Native":
                native = None
        else:
            # same id exists natively?
            if ("Native", i) in B.OBJS:
                native = profile("Native", i)
                conf, logic = "Same id", "Imported copy of a native object with the same id (compares the addon's version with Firestorm's)."
            else:
                gap_rows.append((i, imp, None, "No counterpart mapped", "Not in the pairing table: imported object has no native object with its id."))
                continue
        if native is None:
            gap_rows.append((i, imp, None, "Native counterpart not found", f"Mapped to {P.get(i, ('?',))[0]} but the native object is not in the data."))
            continue
        if imp["armor"] is None or native["armor"] is None:
            unresolved.append((i, f"armor {imp['armor_id']} / {native['armor_id']}"))
        pairs.append((i, imp, native, conf, logic))
        for a in (imp["armor"], native["armor"]):
            if a:
                used_types |= set(a["rows"])
    extra_types = sorted(used_types - set(TYPES))
    all_types = TYPES + extra_types

    wb = Workbook()
    # ---------------- Sheet 1: Pairings
    ws = wb.active
    ws.title = "Pairings"
    fixed = ["Imported id", "Imported name", "Faction", "Class", "Squad size (imp / nat)", "Imported HP (per model)",
             "Imported cost", "Imported armor template", "Imported alt armor (conditional)", "Native counterpart id",
             "Native name", "Native HP (per model)", "Native cost", "Native armor template", "Native alt armor (conditional)",
             "Pairing logic", "Confidence", "Armor structure", "Same damage types listed?", "Rows on one side only",
             "Default % imp", "Default % nat", "DamageScalar % imp", "DamageScalar % nat",
             "Side % imp", "Side % nat", "Rear % imp", "Rear % nat", "Imported weapon damage types", "Native weapon damage types"]
    cols = []
    for t in all_types:
        cols += [f"{t} % imp", f"{t} % nat", f"{t} diff (imp - nat)"]
    ws.append(fixed + cols)
    style_header(ws)
    for i, imp, nat, conf, logic in pairs:
        ia, na = imp["armor"], nat["armor"]
        same, which = one_sided(imp, nat) if ia and na else ("n/a", "armor unresolved")
        r = [i, imp["name"], imp["faction"], imp["class"], f"{imp['squad_n']} / {nat['squad_n']}", imp["hp"], imp["cost"],
             imp["armor_id"], "; ".join(f"{a} [{c}]" for a, c in imp["alts"]), nat["id"], nat["name"], nat["hp"], nat["cost"],
             nat["armor_id"], "; ".join(f"{a} [{c}]" for a, c in nat["alts"]), logic, conf, structure_verdict(imp, nat), same, which,
             ia and ia["default"], na and na["default"], ia and ia["scalar"], na and na["scalar"],
             ia and ia["side"], na and na["side"], ia and ia["rear"], na and na["rear"],
             ", ".join(imp["wdtypes"]), ", ".join(nat["wdtypes"])]
        gi = []
        for t in all_types:
            a, b = val(ia, t), val(na, t)
            d = (a - b) if (a is not None and b is not None) else None
            r += [a, b, d]
            gi.append((listed(ia, t), listed(na, t), d))
        ws.append(r)
        rr = ws.max_row
        for c in ws[rr]:
            c.font = FONT
        for c in (16, 9, 15, 20):
            ws.cell(rr, c).alignment = Alignment(wrap_text=True, vertical="top")
        base = len(fixed)
        for n, (li, ln, d) in enumerate(gi):
            ci, cn, cd = base + 1 + 3 * n, base + 2 + 3 * n, base + 3 + 3 * n
            if not li:
                ws.cell(rr, ci).font = GREY
            if not ln:
                ws.cell(rr, cn).font = GREY
            if li != ln:
                ws.cell(rr, ci).fill = ONESIDE_FILL
                ws.cell(rr, cn).fill = ONESIDE_FILL
            if d:
                ws.cell(rr, cd).fill = DIFF_FILL
    widths = [30, 22, 8, 12, 10, 11, 9, 38, 28, 24, 24, 11, 9, 32, 28, 46, 11, 30, 11, 34] + [9] * 10 + [18, 18] + [9] * (3 * len(all_types))
    finish(ws, widths, "C2")

    # ---------------- Sheet 2: Zone pair detail
    zs = wb.create_sheet("Zone pair detail")
    zi = profile("Imported", "FSC_GDIZoneEnforcerSquad")
    zn = profile("Native", "GDIZoneTrooperSquad")
    ia, na = zi["armor"], zn["armor"]
    zs.append(["Row", "Zone Enforcer (imported) " + str(zi["armor_id"]), "Zone Trooper (native) " + str(zn["armor_id"]),
               "Difference (imp - nat)", "Listed in imported armor?", "Listed in native armor?", "Note"])
    style_header(zs)
    zrows = []

    def add(label, a, b, la="", lb="", note=""):
        d = (a - b) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else ""
        zs.append([label, a, b, d, la, lb, note])
        zrows.append((label, a, b, d, la, lb))

    for t in all_types:
        add(f"Damage taken: {t} (%)", val(ia, t), val(na, t), "yes" if listed(ia, t) else "no (Default)", "yes" if listed(na, t) else "no (Default)",
            "" if listed(ia, t) == listed(na, t) else "row exists on one side only")
    add("Armor Default % (unlisted types)", ia["default"], na["default"])
    add("Armor DamageScalar %", ia["scalar"], na["scalar"])
    add("Side damage scalar %", ia["side"], na["side"])
    add("Rear damage scalar %", ia["rear"], na["rear"])
    add("Flanked penalty %", ia["flanked"], na["flanked"])
    add("HP per model", zi["hp"], zn["hp"])
    add("Models per squad", zi["squad_n"], zn["squad_n"])
    add("Squad HP total", (zi["hp"] or 0) * zi["squad_n"], (zn["hp"] or 0) * zn["squad_n"])
    add("Squad cost", zi["cost"], zn["cost"])
    add("Speed", zi["speed"], zn["speed"])
    add("Armor template", zi["armor_id"], zn["armor_id"])
    add("Alt armor (conditional)", "; ".join(f"{a} [{c}]" for a, c in zi["alts"]) or "none", "; ".join(f"{a} [{c}]" for a, c in zn["alts"]) or "none")
    add("Weapon templates (base)", ", ".join(zi["wnames"]), ", ".join(zn["wnames"]))
    add("Weapon damage types", ", ".join(zi["wdtypes"]), ", ".join(zn["wdtypes"]))
    for r in zs.iter_rows(min_row=2):
        for c in r:
            c.font = FONT
            c.alignment = Alignment(wrap_text=True, vertical="top")
        if r[3].value not in ("", None, 0):
            r[3].fill = DIFF_FILL
        if r[4].value != r[5].value and str(r[0].value).startswith("Damage taken"):
            r[4].fill = r[5].fill = ONESIDE_FILL
    # plain-words conclusion
    diffs = [(l, a, b) for l, a, b, d, la, lb in zrows if l.startswith("Damage taken") and a != b]
    oneside = [l.replace("Damage taken: ", "").replace(" (%)", "") for l, a, b, d, la, lb in zrows
               if l.startswith("Damage taken") and la[:2] != lb[:2]]
    same_vals = [l.replace("Damage taken: ", "").replace(" (%)", "") for l, a, b, d, la, lb in zrows
                 if l.startswith("Damage taken") and a == b and la[:2] == "ye" and lb[:2] == "ye"]
    zs.append([])
    zs.append(["Conclusion (plain words)"])
    zs.cell(zs.max_row, 1).font = BOLD
    lines = []
    lines.append(f"The Zone Enforcer (imported) uses armor {zi['armor_id']}; the Zone Trooper (native) uses {zn['armor_id']}.")
    if oneside:
        lines.append("Answer: NO, the two armors do not list the same damage types. Rows present on one side only: " + ", ".join(oneside) + " (imported has them, native does not)" +
                     ". Where the native armor has no row the unit takes its Default percentage (" + fnum(na["default"]) + "%).")
    else:
        lines.append("Both armors list the same damage-type rows.")
    if diffs:
        lines.append("Types taken at a different percentage: " + "; ".join(f"{l.replace('Damage taken: ','').replace(' (%)','')} imp {fnum(a)}% vs nat {fnum(b)}%" for l, a, b in diffs) + ".")
    else:
        lines.append("Every damage type resolves to the same percentage on both.")
    if same_vals:
        lines.append("Types listed on both sides with identical percentages: " + ", ".join(same_vals) + ".")
    lines.append("The Zone Enforcer's weapon deals " + ", ".join(zi["wdtypes"]) + "; the Zone Trooper's deals " + ", ".join(zn["wdtypes"]) +
                 ". PIERCE is listed in neither armor, so PIERCE hits either unit at the Default " + fnum(na["default"]) + "%.")
    lines.append("HP per model: imported " + str(zi["hp"]) + " vs native " + str(zn["hp"]) +
                 "; squad of " + str(zi["squad_n"]) + " vs " + str(zn["squad_n"]) + " models.")
    lines.append("Survey only. The data does not say which values are right, and no change is proposed.")
    for ln in lines:
        zs.append([ln])
        zs.cell(zs.max_row, 1).font = FONT
        zs.merge_cells(start_row=zs.max_row, start_column=1, end_row=zs.max_row, end_column=7)
        zs.cell(zs.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
        zs.row_dimensions[zs.max_row].height = 32
    for idx, w in enumerate([34, 38, 38, 14, 18, 18, 30], 1):
        zs.column_dimensions[get_column_letter(idx)].width = w
    zs.freeze_panes = "B2"
    zs.auto_filter.ref = f"A1:G{1 + len(zrows)}"

    # ---------------- Sheet 3: Gaps
    gs = wb.create_sheet("Gaps")
    gs.append(["Kind", "Imported id", "Imported name", "Faction", "Class", "Imported armor template", "Closest native (if any)", "Confidence", "Reason / note"])
    style_header(gs)
    for i, imp, nat, kind, note in gap_rows:
        gs.append([kind, i, imp["name"], imp["faction"], imp["class"], imp["armor_id"], "", "", note])
    for i, imp, nat, conf, logic in pairs:
        if conf == "Low":
            gs.append(["Low-confidence pairing", i, imp["name"], imp["faction"], imp["class"], imp["armor_id"], nat["id"], conf, logic])
    for i, why in unresolved:
        gs.append(["Armor could not be resolved", i, "", "", "", "", "", "", why])
    for i in variant_rows:
        e = B.OBJS[("Imported", i)]
        arm = [x.get("Armor") for x in e if B.tag(x) == "ArmorSet"]
        gs.append(["Variant skipped (same family as its base unit)", i, "", "", "", ", ".join(dict.fromkeys(arm)), "", "", "Elite/Heroic/Deployed/Transforming variant; armor listed here, compared through the base row."])
    gs.append(["Why Scrin were missing from Unit_Stats.xlsx", "", "", "Scrin", "", "", "", "",
               "build_unit_stats.py compares the object Side attribute with 'Alien', but the data writes Side=\"ALIEN\" "
               "(upper case), so every Scrin object fails the Side filter. This workbook compares case-insensitively; "
               "Unit_Stats.xlsx itself was not edited (fix: compare side.upper() == 'ALIEN')."])
    for r in gs.iter_rows(min_row=2):
        for c in r:
            c.font = FONT
            c.alignment = Alignment(wrap_text=True, vertical="top")
    finish(gs, [30, 32, 26, 9, 12, 40, 26, 11, 80], "C2")

    # ---------------- Sheet 4: Legend
    ls = wb.create_sheet("Legend")
    ls.append(["Topic", "Note"])
    style_header(ls)
    legend = [
        ("What this is", "Survey of literal data values: each imported unit beside its closest native counterpart, armor by armor. No suggestions; no mod file was touched."),
        ("Sources", "Native: Firestorm Unpacked StableGameplay overlaid by the 1.12 declarations; Imported: _Build/source/assets. Loaded with build_unit_stats.py (read-only import). Generated by build_armor_pairings.py."),
        ("Unit set", "Every imported-origin unit with a price above 0 in Unit_Stats' selection rules, with Scrin included (case-insensitive Side). Elite/Heroic/Deployed variants are collapsed into their base row (see Gaps). Squads resolve to their member model for armor and HP; cost is the squad price."),
        ("% columns", "Percent of damage taken (lower = tougher). Value is the template's row for that type, or its Default when the type is not listed. 100 = full damage."),
        ("Grey italic number", "The armor does NOT list that damage type; the number shown is the Default fall-through."),
        ("Yellow cells", "The type is listed on one side only."),
        ("Orange diff cell", "Imported minus native percent is not zero. Positive = imported takes more damage; negative = imported takes less."),
        ("Same damage types listed?", "yes = both armors list exactly the same set of damage-type rows; no = rows exist on one side only (named in the next column)."),
        ("Armor structure", "identical template; same rows and values under another name; same row set with different values; or a different row set."),
        ("Side / Rear %", "Extra multipliers for side and rear hits on that armor (100 = none)."),
        ("DamageScalar %", "Overall multiplier applied by the armor template on top of the per-type percent."),
        ("Pairing logic", "Same faction where possible; then same role/class/tier by price and weapon family. Same-id objects (imported copies of native objects) pair with themselves. Where several natives fit, the alternatives are named in the logic column."),
        ("Confidence", "High = same unit line or same weapon template; Medium = same role and tier; Low = class/price only, role differs (also listed on Gaps); Same id = imported copy of a native object."),
        ("Alt armor (conditional)", "Armor sets that apply only under a condition (upgrade, deployed, shield). Shown as text; the % columns use the base armor."),
        ("Damage types", "CANNON, ROCKET, GRENADE, GUN, SNIPER, FLAME, LASER, BLAST, PIERCE, FORCE, REFLECTED, TIBERIUM, MINE, plus any other row found in the armors used here (listed after MINE if any)."),
        ("Known limits", "Display names come from the object's DisplayName key (the string table is not in the data). Prerequisites/tech not shown. Native Nod Obelisk and other stock units are not in the recovered data. Weapon damage types are those of the base weapon set only."),
    ]
    for t, n in legend:
        ls.append([t, n])
    for r in ls.iter_rows(min_row=2):
        for c in r:
            c.font = FONT
            c.alignment = Alignment(wrap_text=True, vertical="top")
    finish(ls, [30, 130], "A2")
    wb.save(out)
    print("pairs:", len(pairs), "gaps:", len(gap_rows), "variants:", len(variant_rows), "unresolved:", unresolved, "types:", all_types, "->", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "Armor_Pairings.xlsx"))
