"""Write docs/TECH_AUDIT.md from reports/tech-audit-c36.json (made by tools/audit_tech_c36.py).

    python tools/write_tech_audit_md.py [--before reports/tech-audit-c36-noon004.json]

Verdicts come from the data plus the reviewed classifications below; nothing in the table is typed by hand.
"""
from pathlib import Path
import json, re, sys, xml.etree.ElementTree as E
F = Path(__file__).resolve().parents[1]; S = F / '_Build/source'; N = '{uri:ea.com:eala:asset}'
rep = json.loads((F / 'reports/tech-audit-c37.json').read_text(encoding='utf-8'))
before = None
if '--before' in sys.argv:
    before = {r['tech']: r for r in json.loads((F / sys.argv[sys.argv.index('--before') + 1]).read_text(encoding='utf-8'))['techs']}

# squads show the techs their soldiers carry: resolve InitialPayload members
members = {}
for p in list((S / 'kw-converted').glob('render_GameObject_*Squad*.xml')):
    for e in E.parse(p).getroot():
        ip = [x.get('Name') for x in e.iter(N + 'InitialPayload')]
        if ip: members[e.get('id')] = ip
effect_of = {}
for r in rep['techs']:
    for o in r['real_effect_objects']: effect_of.setdefault(o, set()).add(r['tech'])

FIXED = {
    'Upgrade_NodTechCenterChargedParticleBeam': 'Centurion listed Charged Particle Beams twice; its second slot now shows Electromagnetic Plating, which the Centurion really gets (3 modules). Display only.',
    'Upgrade_FSC_NODElectromagneticPlating': 'Now shown on the Centurion (was missing; CPB was listed twice).',
    'Upgrade_GDIArmoryRailgunTechAccelerator': 'Fault (c), KW form: the Mammoth Tank and Mammoth Tank MK.II show the Rail Guns icon while their text listed only Rail Accelerators. The data gives both techs (Rail Guns swaps in the railgun weapon; Rail Accelerators speeds it up). Text now lists "Rail Guns (Tech Center)" before "Rail Accelerators (Advanced Battle Lab)", as in TW 0.1.4. (`FSC_GDIMammothMKIV` itself is not compiled into KW.)',
    'Upgrade_GDIArmoryRailgunTech': "Icon fixed: `Button_UpgradeRailGun` pointed at TW's `PackedImages_012` cell (0,133); KW's own atlas of that name holds the **Sniper** icon there. Now KW's own Rail Gun cell (`PackedImages_022` 133,133). Also fixes the four rail loadout buttons that use the same image. Its text is now listed on every unit that really gets it (see *Text fixes*).",
}
DECIDE = {}  # C-37: the owner decided every item of the former list (2026-11-19); see RESOLVED
RESOLVED = {
    'Upgrade_AlienIonAtmosphere': "Owner: make it work. 0.1.4: the seven structures that listed it (Control Center, Reactor, Power Projector, Growth Accelerator, Outpost, Spore Pod, Control Node) now carry the Stasis Chamber's own storm spawner, triggered by the research (their dummy-drone tier markers are kept).",
    'Upgrade_AlienShockTrooperBlinkPack': "Owner: they should get Blink Packs. They already do: the Explorer's and the Mastermind's blink powers (`SpecialPower_UseBlinkPack`, `SpecialPower_UseMastermindBlinkPack`) need this research in their SpecialPowerTemplate. The C-36 audit did not follow that gate. No data change.",
    'Upgrade_BlackHandBlackTemplarsUpgrade': "Owner: they should be affected. They are: the squads (Militant, Militant Rocket, Confessor, both Mutant squads) gain a Black Hand Templar member; the soldiers show the squad's row. The C-36 audit counted only the soldier objects. No data change.",
    'Upgrade_GDIArmorySonicWeaponry': "Owner: the sonic variants are loadout buttons; the research must govern them. It does: `Upgrade_SelectLoad_SonicArtillery` (the Missile Battery and Ripple Rocket Battery sonic loadout) needs this research, and the mobile Rhino's seismic shells come with its deployed form. No data change.",
    'Upgrade_NODStealthGenerator': "Owner: it should apply to the Venom. It does: the Venom's own Activate Stealth Generator purchase (`Upgrade_ActivateVenomStealth`) needs this research. No data change.",
    'Upgrade_FSC_NODElectromagneticPlating': "Icon shared with Adaptive Armor: owner keeps the current icon. 0.1.4 extends it to 11 more Nod units (TECH_COVERAGE_IMPLEMENTED.md).",
    'Upgrade_FSC_NODRedTiberiumCore': "Icon shared with Tiberium Core Missiles: owner keeps the current icon.",
    'Upgrade_OverlordsBlessing': "Icon: owner keeps it as is.",
    'Upgrade_OverlordsCalling': "Image: owner keeps it as is.",
}
OK_DISPLAY_STRUCTURES = {'Upgrade_GDIBattleDrone'}

def row_verdict(r):
    notes = []; verdict = 'OK'
    shown_wo = list(r['shown_without_effect'])
    # squads: OK when a member carries the effect
    shown_wo = [o for o in shown_wo if not any(r['tech'] in effect_of.get(m, ()) for m in members.get(o, []))]
    if r['tech'] in OK_DISPLAY_STRUCTURES and shown_wo:
        notes.append('shown on production structures as their "Upgrades:" tooltip list (units built there get it): convention, OK'); shown_wo = []
    if r['tech'] in FIXED: verdict = 'FIXED'; notes.append(FIXED[r['tech']])
    if r['displayed_twice_on']: verdict = 'FIXED' if r['tech'] in FIXED else 'MISMATCH'; notes.append('listed twice on ' + ', '.join(r['displayed_twice_on']))
    if r['tech'] in RESOLVED: notes.append(RESOLVED[r['tech']])
    if r.get('indirect_effect'): notes.append('indirect: ' + '; '.join(f'{k} ({v})' for k, v in sorted(r['indirect_effect'].items())[:6]))
    if r['tech'] in DECIDE:
        verdict = 'OWNER' if verdict == 'OK' else verdict + ' + OWNER'; notes.append(DECIDE[r['tech']])
    elif shown_wo:
        verdict = 'OWNER'; notes.append('shown without an effect on: ' + ', '.join(shown_wo))
    if not r['icon']: notes.append('no icon (never displayed in a tech row; the research button has its own image)')
    if r['real_effect_objects'] == [] and not r['displayed_on']:
        notes.append('unlock/prerequisite tech: no unit module, gates commands or powers')
    return verdict, ' '.join(notes)

lines = ['# Tech audit (KW edition, C-37, 0.1.4)', '',
 'Every researchable tech in the Kane\'s Wrath edition (`UpgradeTemplate Type="PLAYER"` with a cost or research time): '
 'its icon, its text, the units whose data really react to it, and the units whose tech row shows it. Generated by '
 '`tools/audit_tech_c36.py` (data) and `tools/write_tech_audit_md.py` (this page) from what the build compiles and the '
 'merged CSF. Icons were rendered from the atlas each record really resolves to in KW (mod atlas or KW stock atlas) and '
 'checked by eye: `reports/tech-icons-c36.png`.', '',
 '## How to read it', '',
 '- **Real effect**: playable objects (not husks, PVE copies, AI copies or subfaction aliases) with a module, weapon, '
 'or projectile that names the tech. **Shown on**: objects whose `DisplayUpgrade` list (the selection panel\'s tech row '
 'and, on structures, the tooltip "Upgrades:" list) contains it.',
 '- A unit that gets a tech but does not show it is normal: the row holds a few icons; it is listed in the JSON '
 '(`effect_not_shown`), not as a fault.',
 '- Verdict **FIXED**: pure mismatch fixed in 0.1.3 (no balance change). **OWNER**: data and text/icon disagree and '
 'the right answer is a design choice; listed under *Needs owner decision*. **OK**: icon, text and data agree.', '',
 '## Changed in 0.1.4 (compile-noon-006, C-37)', '',
 '- The approved tech coverage proposal, Air Supremacy removed, Kodiak and Saboteur text-only claims removed, Zone Lancer and Zone Enforcer Jump Jets: `docs/TECH_COVERAGE_IMPLEMENTED.md`.',
 '- The audit now also follows indirect gates (`indirect_effect` in the JSON): a special power or loadout upgrade that needs the tech, a squad that reacts to it, a form the unit deploys into. Four items of the former owner list were such gates.', '',
 '## Fixed in 0.1.3 (compile-noon-005)', '']
for t, s in FIXED.items(): lines.append(f'- `{t}`: {s}')
lines += ['- `Button_PurchaseAvatarInvisibility` (the Avatar\'s stealth purchase button, an object upgrade, not a research): '
          'pointed at TW\'s `PackedImages_007` cell (1,132); in KW that cell is a padlocked Scrin button. Now KW\'s Nod stealth-field '
          'icon (`PackedImages_016` 67,133).', '',
          'Only two image records in the whole mod point at an atlas the mod does not ship (and so resolve to KW\'s different '
          'stock atlas of the same name): the two above. The other five such records match KW\'s stock records exactly.', '',
          '## Text fixes ported from TW 0.1.4 (same edits, each checked against the KW data)', '',
          "TW fixed the same kind of faults in its 0.1.4 (B-07). The owner's rule is that both editions show the same thing, so "
          'every TW text edit was ported, but only where the **KW** data proves it (`tools/author_tech_text_c36.py`; output '
          '`tech-strings-c36.json`, applied by `build_kw_localization.py`, whole label asserted). Text only: no unit, cost or '
          'effect changed.', '',
          '| Fix | Labels |', '|---|---|']
ts = json.loads((F / 'tech-strings-c36.json').read_text(encoding='utf-8'))
grp = {}
for e in ts['edits']: grp.setdefault((e['kind'], e['added']), []).append(e['key'])
for (kind, added), keys in grp.items():
    what = f'"{added}" added to the Upgrades list' if kind == 'up' else f'"{added}" added to the Researches list'
    lines.append(f'| {what} | ' + ', '.join(f'`{k}`' for k in keys) + ' |')
for old_t, n in ts['tank_armory_to_tech_center'].items():
    lines.append(f'| "{old_t}" -> "(Tech Center)" (researched at the Tech Center, `GDIArmory`; the Tank Armory, `GDIMedicalBay`, does not) | {n} lines |')
lines += ['', '**Where KW differs from TW, and why** (TW edits not made in KW, because the KW data does not give the unit that tech):', '']
for sk in ts['skipped']:
    lines.append(f'- `{sk.get("key", "-")}`: TW added `{sk["tech"]}`; {sk["reason"]}. Text left as is.')
lines += ['', '## Owner decisions (2026-11-19), resolved', '']
for t_, n_ in RESOLVED.items(): lines.append(f'- `{t_}`: {n_}')
lines += ['', '## Needs owner decision', '']
rows = rep['techs']
open_ = 0
for r in rows:
    v, n = row_verdict(r)
    if 'OWNER' in v: lines.append(f'- **{r["name"]}** (`{r["tech"]}`): {n}'); open_ += 1
if not open_: lines.append('None.')
lines += ['', '## Full table', '',
          '| Tech | Name | Icon (atlas) | Real effect (units) | Shown on | Description (first line) | Verdict | Notes |',
          '|---|---|---|---|---|---|---|---|']
for r in rows:
    v, n = row_verdict(r)
    eff = ', '.join(r['real_effect_names'][:8]) + (f' (+{len(r["real_effect_names"]) - 8})' if len(r['real_effect_names']) > 8 else '')
    desc = (r['description'] or '').split('\n')[0].replace('|', '/')[:90]
    lines.append(f'| `{r["tech"]}` | {r["name"]} | `{r["icon"] or "-"}` ({r["icon_atlas"] or "KW stock"}) | {eff or "-"} | {len(r["displayed_on"])} | {desc} | {v} | {n} |')
(F / 'docs/TECH_AUDIT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('docs/TECH_AUDIT.md', len(rows), 'techs')
