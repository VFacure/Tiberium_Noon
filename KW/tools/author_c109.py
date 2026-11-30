"""C-109 (KW): campaign free-crawler powers kept until a crawler is picked; the Wolf's formation ghost in preview format.

    python tools/author_c109.py            dry run (prints what would change)
    python tools/author_c109.py --write    applies the change (idempotent: it can be re-run)

1. The human free-choice powers (the six free crawlers and the Scrin free Mobile Portals) also forbade
   Upgrade_FR_CampaignAIBlocked, the player upgrade that keeps the campaign AI from fielding crawlers. That upgrade had no
   DO_NOT_TRANSFER and is granted by a helper in each AI player's default team, so a mission that hands an AI's team or
   assets to the player (Temple Prime hands teamPlyrNOD_D to the player) could disable every unused free crawler for the
   rest of the mission. Now the human powers forbid only Upgrade_FSC_FreeCrawlerChosen (granted only by a pick: picking
   one crawler still disables the others), and the AI block is DO_NOT_TRANSFER. The AI's own crawler powers keep the block.
   tools/author_crawler_ai.py (the legacy generator) is brought in line so a re-run cannot restore the old dependency.
2. The Wolf's formation ghost (FSC_Wolf_FormationPreview) was its body mesh, not a preview mesh: it carried the body's
   bump-map vertex data (Tangents, Binormals) and body texture coordinates (-0.66 to 1.97), unlike every stock preview
   mesh and the mod's working previews (no tangent frame, both UV sets within 0..1). 21 other units had the same cause:
   their ghost was a mod body model (or, for the Colossus and the EP1 Stealth Tank, a body-derived "_FP" container).
   Each now draws the stock preview of its matching stock unit (the Predator's for the light and medium GDI tanks, the
   Juggernaut's, the Titan's, the Mammoth's, the Orca's, the Stealth Tank's, the Avatar's, the Raider's) or the mod's
   Support Crawler preview for the other crawlers. Those previews already ship in this build.

The scan over every unit's formation preview, and over every shipped campaign map, is tools/validate_c109.py.
"""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as E

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]
B = F / '_Build'
A = B / 'source/assets'
WRITE = '--write' in sys.argv
BLOCK = 'Upgrade_FR_CampaignAIBlocked'
HUMAN_POWERS = ['SpecialPower_FSC_Free' + f + r + 'Crawler' for f in ('GDI', 'NOD') for r in ('Offensive', 'Defensive', 'Support')] + \
               ['SpecialPower_FSC_FreeAlienMobilePortals']
changes = []


def put(path, old, new):
    if old != new:
        changes.append(str(path.relative_to(F)))
        if WRITE:
            path.write_bytes(new.encode('utf-8'))


def text(path):
    return path.read_bytes().decode('utf-8')


# 1a. The human free powers: only the pick disables them.
block_line = re.compile(r'[ \t]*<ForbiddenUpgrade>' + BLOCK + r'</ForbiddenUpgrade>\r?\n')
for power in HUMAN_POWERS:
    p = A / f'SpecialPowerTemplate_{power}.xml'
    old = text(p)
    put(p, old, block_line.sub('', old))

# 1b. The AI block stays with the AI player.
p = B / 'source/kw-generated/CrawlerAI.xml'
old = text(p)
new = old.replace(f'<UpgradeTemplate id="{BLOCK}" Type="PLAYER" BuildCost="0" BuildTime="0s" />',
                  f'<UpgradeTemplate id="{BLOCK}" Type="PLAYER" BuildCost="0" BuildTime="0s" Options="DO_NOT_TRANSFER" />')
assert new != old or f'id="{BLOCK}" Type="PLAYER" BuildCost="0" BuildTime="0s" Options="DO_NOT_TRANSFER"' in old, 'AI block template not found'
put(p, old, new)

# 1c. The legacy generator agrees with the source (it refuses to run on current source, but must not encode the old rule).
p = F / 'tools/author_crawler_ai.py'
old = text(p)
new = old.replace(
    " for name,typ in [('Upgrade_FR_CampaignAIBlocked','PLAYER'),('Upgrade_FR_AIControllerCreated','PLAYER')]+[('Upgrade_FR_AIChoice'+c,'OBJECT') for c in ['Offensive','Defensive','Support']]:\n"
    "  child(out,'UpgradeTemplate',id=name,Type='PLAYER' if host_powers and 'AIChoice' in name else typ,BuildCost='0',BuildTime='0s')\n",
    " for name,typ in [('Upgrade_FR_CampaignAIBlocked','PLAYER'),('Upgrade_FR_AIControllerCreated','PLAYER')]+[('Upgrade_FR_AIChoice'+c,'OBJECT') for c in ['Offensive','Defensive','Support']]:\n"
    "  u=child(out,'UpgradeTemplate',id=name,Type='PLAYER' if host_powers and 'AIChoice' in name else typ,BuildCost='0',BuildTime='0s')\n"
    "  if name=='Upgrade_FR_CampaignAIBlocked':u.set('Options','DO_NOT_TRANSFER')  # C-109: the block stays with the AI player\n")
new = new.replace(
    "    spfile,spr=editable(assets/('SpecialPowerTemplate_'+original+'.xml'));d=spr[0].find(t('GameDependency'))\n"
    "    if d is None:d=child(spr[0],'GameDependency')\n"
    "    child(d,'ForbiddenUpgrade').text='Upgrade_FR_CampaignAIBlocked';save(spfile,spr);changed.append(str(spfile))\n",
    "    # C-109: the human free power is not touched; only a pick (Upgrade_FSC_FreeCrawlerChosen) disables it.\n")
new = new.replace(
    " p,r=editable(assets/'SpecialPowerTemplate_SpecialPower_FSC_FreeAlienMobilePortals.xml');d=r[0].find(t('GameDependency'))\n"
    " if d is None:d=child(r[0],'GameDependency')\n"
    " child(d,'ForbiddenUpgrade').text='Upgrade_FR_CampaignAIBlocked';save(p,r);changed.append(str(p))\n", "")
put(p, old, new.replace('\n', '\r\n') if b'\r\n' in p.read_bytes() and '\r\n' not in new else new)

# 2. Formation ghosts: every unit whose FORMATION_PREVIEW drew a mod body model (or a body-derived mesh) now draws the
#    proven stock preview of the matching stock unit, as stock units do. The left side is checked by validate_c109.py.
sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import resolve  # noqa: E402
PREDATOR, JUGGERNAUT, TITAN, MAMMOTH = 'W3DMesh:GUPREDTANK_FP_FS', 'W3DMesh:GUBEHEMOTH_FP', 'W3DMesh:GUTITAN_FP', 'W3DMesh:GUMAMM_FP_FS'
GHOSTS = {
    'FSC_GDIWolf': ('W3DMesh:FSC_Wolf_FormationPreview', PREDATOR),
    'FSC_GDIRhino': ('W3DContainer:FSC_GUL_VEHICLEAG_SKN', PREDATOR),
    'FSC_GDIRhino_Veteran': ('W3DContainer:FSC_GUL_VEHICLEAG_SKN', PREDATOR),
    'FSC_GDIRhino_Heroic': ('W3DContainer:FSC_GUL_VEHICLEAG_SKN', PREDATOR),
    'FSC_GDIRhino_Elite': ('W3DContainer:FSC_GUL_VEHICLEAG_SKN', PREDATOR),
    'FSC_GDIThunderhead': ('W3DContainer:FSC_GUL_VEHICLEJ_SKN', PREDATOR),
    'FSC_GDIThunderhead_Veteran': ('W3DContainer:FSC_GUL_VEHICLEJ_SKN', PREDATOR),
    'FSC_GDIThunderhead_Heroic': ('W3DContainer:FSC_GUL_VEHICLEJ_SKN', PREDATOR),
    'FSC_GDIThunderhead_Elite': ('W3DContainer:FSC_GUL_VEHICLEJ_SKN', PREDATOR),
    'FSC_GDIPaladinTank': ('W3DContainer:FSC_GUPREDTANK2_SKN', PREDATOR),
    'FSC_GDIHunterTank': ('W3DContainer:FSC_GUVEHICLEV_SKN', PREDATOR),
    'FSC_GDIJuggernaught_EP1': ('W3DContainer:FSC_GUL_VEHICLEG_SKN', JUGGERNAUT),
    'FSC_GDIColossus': ('W3DContainer:FSC_GUTITAN_FP', TITAN),
    'FSC_GDIMammothTank_EP1': ('W3DContainer:FSC_GUL_VEHICLED_SKN', MAMMOTH),
    'FSC_GDIArcus': ('W3DContainer:FSC_GUX_AIRCRAFTS_SKN', 'W3DMesh:GUORCA_FP_FS'),
    'FSC_GDIDefensiveCrawler': ('W3DContainer:FSC_GUX_CRAWLERA_SKN', 'W3DContainer:FSC_GUX_CRAWLERC_FP'),
    'FSC_GDIOffensiveCrawler': ('W3DContainer:FSC_GUX_CRAWLERB_SKN', 'W3DContainer:FSC_GUX_CRAWLERC_FP'),
    'FSC_NODDefensiveCrawler': ('W3DContainer:FSC_NUX_CRAWLERA_SKN', 'W3DContainer:FSC_NUX_CRAWLERC_FP'),
    'FSC_NODOffensiveCrawler': ('W3DContainer:FSC_NUX_CRAWLERB_SKN', 'W3DContainer:FSC_NUX_CRAWLERC_FP'),
    'FSC_NODStealthTank_EP1': ('W3DContainer:FSC_Fix069_NUM_VEHICLEE_FP', 'W3DMesh:NUSTLTHTNK_FP'),
    'FSC_NODCenturion': ('W3DContainer:FSC_NUVEHICLEV_SKN', 'W3DMesh:NUMECH_FP_FS'),
    'FSC_NODMontauk': ('W3DContainer:FSC_NUMONTAUK_SKN', 'W3DMesh:NURADR_FP_FS'),
}
state = re.compile(r'(<ModelConditionState[^>]*ConditionsYes="[^"]*FORMATION_PREVIEW[^"]*"[^>]*>\s*<Model Name=")([^"]+)(")', re.S)
pending = {}
for unit, (old_model, new_model) in GHOSTS.items():
    p = resolve('GameObject:' + unit)
    assert p and p.exists(), unit
    t = pending.get(p) or text(p)
    obj = re.search(r'<GameObject id="' + re.escape(unit) + r'".*?</GameObject>', t, re.S)
    assert obj, (unit, p)
    body = state.sub(lambda m: m.group(1) + (new_model if m.group(2) == old_model else m.group(2)) + m.group(3), obj.group(0))
    previews = [m.group(2) for m in state.finditer(body)]
    assert previews and old_model not in previews and new_model in previews, (unit, previews)
    pending[p] = t[:obj.start()] + body + t[obj.end():]
for p, new in pending.items():
    put(p, text(p), new)


# 3. The reviewed field changes, as tools/validate_gameplay_source_parity.py sees them (same before/after files and the
#    same flattening), recorded in reports/c109-approved-fields.json; nothing else new is approved.
import collections  # noqa: E402
import json  # noqa: E402


def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}
    out[p + '#'] = (e.text or '').strip()
    seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]
        j = seen[tag]
        seen[tag] += 1
        out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


ix = json.loads((B / 'inputs/tw-golden-index.json').read_text())
cv = json.loads((B / 'reports/source-conversion-map.json').read_text())
approved = []
for key in ['SpecialPowerTemplate:' + p for p in HUMAN_POWERS] + ['GameObject:' + u for u in GHOSTS]:
    if key not in ix:
        continue
    rel = ix[key]['file']
    before_path = B / rel
    if (B / 'ai-baseline' / before_path.name).exists():
        before_path = B / 'ai-baseline' / before_path.name
    if rel not in cv:
        continue
    after_path = B / cv[rel]
    if (B / 'ai-baseline' / after_path.name).exists():
        after_path = B / 'ai-baseline' / after_path.name
    ident = key.split(':', 1)[1]
    before = flat(next(e for e in E.parse(before_path).getroot() if e.get('id') == ident))
    after = flat(next(e for e in E.parse(after_path).getroot() if e.get('id') == ident))
    for path in sorted(before.keys() | after.keys()):
        x, y = before.get(path), after.get(path)
        if x == y:
            continue
        intended = (key.startswith('GameObject:') and path.endswith('/Model[0]@Name') and y in {n for _, n in GHOSTS.values()}) or \
                   (key.startswith('SpecialPowerTemplate:') and '/GameDependency[0]/ForbiddenUpgrade[' in path)
        if intended:
            approved.append({'asset': key, 'path': path, 'before': x, 'after': y})
report = {'purpose': 'C-109: free-crawler powers depend only on the pick; formation ghosts use the matching stock previews',
          'fields': approved}
out = F / 'reports/c109-approved-fields.json'
old_report = out.read_text(encoding='utf-8') if out.exists() else ''
new_report = json.dumps(report, indent=1)
if old_report != new_report:
    changes.append(str(out.relative_to(F)))
    if WRITE:
        out.write_text(new_report, encoding='utf-8')
print(f'{len(approved)} reviewed field changes recorded for the source parity check')
print(('Changed: ' if WRITE else 'Would change: ') + (', '.join(changes) if changes else 'nothing (already applied)'))
