"""C-36 (KW 0.1.3): crawler queues, tech display/icon fixes, AI opening silos, AI crawler deploy path.

    python tools/author_c36.py            (dry run: checks every anchor, writes nothing)
    python tools/author_c36.py --write    (applies the edits once; asserts the old text first)

Every edit replaces an exact, asserted piece of text, so running it twice fails loudly instead of editing twice.
What each block does and why is in docs/CRAWLER_QUEUES_C36.md, docs/TECH_AUDIT.md and docs/AI_CRAWLERS.md.
Writes reports/c36-authoring.json (files, old/new sha256) and reports/command-queue-overrides-c36.json.
"""
from pathlib import Path
import sys, json, hashlib, re, copy, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'
WRITE = '--write' in sys.argv
NS = 'uri:ea.com:eala:asset'; N = '{' + NS + '}'; E.register_namespace('', NS)
edits = {}  # path -> (old text, new text)

def text(p):
    p = Path(p)
    return edits[p][1] if p in edits else p.read_text(encoding='utf-8')

def replace(p, old, new, count=1):
    p = Path(p); s = text(p); n = s.count(old)
    assert n == count, (str(p), 'expected', count, 'found', n, old[:120])
    s2 = s.replace(old, new); edits[p] = (edits[p][0] if p in edits else p.read_text(encoding='utf-8'), s2)

def cmds(xml, set_id):
    m = re.search(r'<LogicCommandSet id="%s">(.*?)</LogicCommandSet>' % re.escape(set_id), xml, re.S)
    assert m, set_id
    return re.findall(r'<Cmd>([^<]*)</Cmd>', m.group(1))

def set_cmds(p, set_id, new_list, indent):
    s = text(p); m = re.search(r'(<LogicCommandSet id="%s">)(.*?)(\s*</LogicCommandSet>)' % re.escape(set_id), s, re.S)
    body = ''.join('\n' + indent + '<Cmd>' + c + '</Cmd>' for c in new_list)
    replace(p, m.group(0), m.group(1) + body + m.group(3))

AI = S / 'kw-generated/CrawlerAI.xml'
queue_rows = []

def queue(p, set_id, new_list, indent, why):
    before = cmds(text(p), set_id)
    set_cmds(p, set_id, new_list, indent)
    queue_rows.append({'queue': set_id, 'file': str(Path(p).relative_to(F)), 'before_commands': before,
                       'after_commands': new_list, 'removed_commands': sorted(set(before) - set(new_list)),
                       'added_commands': sorted(set(new_list) - set(before)), 'why': why})

# ---------------------------------------------------------------- item 1: crawler vehicle queues
POOL = {  # War Factory order (GDIWarFactoryCommandSet / NODDropZoneCommandSet), the Support Crawler's reduced pool
    'GDI': ['Command_ConstructGDIFalcon', 'Command_ConstructGDIPredator', 'Command_ConstructGDIHarvester',
            'Command_ConstructGDIMCV', 'Command_ConstructGDIMRT'],
    'NOD': ['Command_ConstructNODAttackBike', 'Command_ConstructNODScorpionBuggy', 'Command_ConstructNODRaiderTank',
            'Command_ConstructNODHarvester', 'Command_ConstructNODMCV'],
}
wf = {'GDI': cmds((S / 'assets/LogicCommandSet_GDIWarFactoryCommandSet.xml').read_text(encoding='utf-8'), 'GDIWarFactoryCommandSet'),
      'NOD': cmds((S / 'assets/LogicCommandSet_NODDropZoneCommandSet.xml').read_text(encoding='utf-8'), 'NODDropZoneCommandSet')}
for f, pool in POOL.items():  # the pool is in the War Factory's own order
    assert [c for c in wf[f] if c in pool] == pool, (f, wf[f])
# GDI Support Crawler: the Guardian MRT and Heavy Harvester are TRANSPORT vehicles; built at the airfield-type
# Support Crawler they stay greyed (live, noon-004). They are ordered through proxy objects that are not transports
# and replace themselves with the real unit on creation (FSC_SupportCrawlerOrder_*, below).
PROXY = {'Command_ConstructGDIHarvester': 'Command_FSC_SupportCrawlerOrder_GDIHarvester',
         'Command_ConstructGDIMRT': 'Command_FSC_SupportCrawlerOrder_GDIMRT'}
for f in ('GDI', 'NOD'):
    for p, sid, ind in [(S / f'assets/LogicCommandSet_{f}SupportCrawler_StructureAircraftCommandSet.xml', f'FSC_{f}SupportCrawler_StructureAircraftCommandSet', '    '),
                        (AI, f'FR_AI_FSC_{f}SupportCrawler_StructureAircraftCommandSet', '    ')]:
        cur = cmds(text(p), sid); pool = POOL[f]
        assert set(pool) <= set(cur), (sid, cur)
        first = min(cur.index(c) for c in pool)
        rest = [c for c in cur if c not in pool]
        new = rest[:first] + [PROXY.get(c, c) if f == 'GDI' else c for c in pool] + rest[first:]
        queue(p, sid, new, ind, f'{f} Support Crawler reduced vehicle pool in War Factory order'
              + ('; Guardian MRT and Heavy Harvester ordered through non-transport proxies' if f == 'GDI' else ''))
    for p, sid, ind in [(S / f'assets/LogicCommandSet_{f}DefensiveCrawler_DeployedCommandSet.xml', f'FSC_{f}DefensiveCrawler_DeployedCommandSet', '    '),
                        (AI, f'FR_AI_FSC_{f}DefensiveCrawler_DeployedCommandSet', '    ')]:
        cur = cmds(text(p), sid); pool = POOL[f]
        assert cur[-1] == f'Command_Construct{f}MCV' and not (set(pool) - {f'Command_Construct{f}MCV'}) & set(cur), (sid, cur)
        new = pool + [c for c in cur if c not in pool]
        queue(p, sid, new, ind, f'{f} Defensive Crawler: the Support Crawler pool first, in War Factory order (MCV moved from the end)')

def proxy_object(real, cmd):
    src = S / f'kw-converted/render_GameObject_{real}.xml'
    g = copy.deepcopy(next(e for e in E.parse(src).getroot() if e.get('id') == real))
    g.set('id', 'FSC_SupportCrawlerOrder_' + real)
    g.set('KindOf', ' '.join(k for k in g.get('KindOf').split() if k not in ('TRANSPORT', 'HARVESTER')))
    g.set('EditorSorting', 'UNIT'); g.set('ForceLuaRegistration', 'False')
    for c in list(g):
        if c.tag.replace(N, '') not in ('DisplayName', 'GameDependency', 'ArmorSet', 'LocomotorSet', 'Draws', 'Behaviors', 'AI', 'Body', 'Geometry', 'EvaEvents', 'ShadowInfo', 'VisionInfo'):
            g.remove(c)
    ai = g.find(N + 'AI')  # harvester/transport AI modules have no place on a short-lived order object
    if ai is not None:
        for c in list(ai): ai.remove(c)
        E.SubElement(ai, N + 'AIUpdate', {'id': 'ModuleTag_AI', 'AutoAcquireEnemiesWhenIdle': 'NO'})
    beh = g.find(N + 'Behaviors')
    for c in list(beh):
        if c.tag.replace(N, '') != 'Physics': beh.remove(c)
    up = 'Upgrade_FSC_SupportCrawlerOrderDeliver'
    E.SubElement(beh, N + 'GrantUpgradeCreate', {'id': 'ModuleTag_FSC_OrderDeliver', 'UpgradeToGrant': up, 'GiveOnBuildComplete': 'False'})
    r = E.SubElement(beh, N + 'ReplaceSelfUpgrade', {'id': 'ModuleTag_FSC_OrderReplace', 'NewObjectUnpackTime': '0s', 'DisabledDuringUnpack': 'False', 'CheckBuildAssistant': 'False'})
    E.SubElement(r, N + 'TriggeredBy').text = up; E.SubElement(r, N + 'ReplacementTemplate').text = real
    s = E.tostring(g, encoding='unicode').replace(' xmlns="%s"' % NS, '')
    return ('  ' + s + '\n  <LogicCommand id="%s" Type="UNIT_BUILD" Options="">\n    <Object>FSC_SupportCrawlerOrder_%s</Object>\n  </LogicCommand>\n' % (cmd, real))

# ---------------------------------------------------------------- item 3: two free silos with the AI's first crawler
SILO = {'GDI': 'GDITiberiumSilo', 'NOD': 'NODTiberiumSilo'}
PATTERNS = {'A': [(-210, 130), (-210, -130)], 'B': [(40, 230), (-130, 230)], 'C': [(40, -230), (-130, -230)], 'D': [(-230, 0), (-150, 210)]}
def silo_assets(f):
    out = []
    for k, offs in PATTERNS.items():
        out.append(f'''  <ObjectCreationList id="FR_OCL_AIOpeningSiloPair{f}{k}">''')
        for x, y in offs:
            out.append(f'''    <CreateObject Count="1" Options="IGNORE_COMMANDPOINT_LIMIT" Disposition="ON_GROUND_ALIGNED SPAWN_AROUND">
      <CreateObject>{SILO[f]}</CreateObject>
      <Offset x="{x}" y="{y}" z="0" />
    </CreateObject>''')
        out.append('  </ObjectCreationList>')
        out.append(f'''  <GameObject id="FR_AIOpeningSiloPattern{f}{k}" Side="{'GDI' if f == 'GDI' else 'NOD'}" EditorSorting="SYSTEM" KindOf="IMMOBILE UNATTACKABLE NO_COLLIDE NOT_AUTOACQUIRABLE IGNORE_FOR_VICTORY IGNORED_IN_FINDPOSITIONAROUND" CommandPoints="0">
    <Behaviors>
      <OCLUpdate id="ModuleTag_FR_PlaceSilos" OCL="FR_OCL_AIOpeningSiloPair{f}{k}" MinDelay="100" MaxDelay="100" Amount="1" />
      <LifetimeUpdate id="ModuleTag_Lifetime" MinLifetime="2s" MaxLifetime="2s" DeathType="NONE" />
      <DestroyDie id="ModuleTag_Cleanup">
        <DieMuxData DeathTypes="ALL" />
      </DestroyDie>
    </Behaviors>
    <Body>
      <ActiveBody id="ModuleTag_Body" MaxHealth="1" />
    </Body>
  </GameObject>''')
    out.append(f'''  <ObjectCreationList id="FR_OCL_AIOpeningSilos{f}">
    <CreateObject Count="1" Options="IGNORE_COMMANDPOINT_LIMIT" Disposition="LIKE_EXISTING">
''' + ''.join(f'      <CreateObject>FR_AIOpeningSiloPattern{f}{k}</CreateObject>\n' for k in PATTERNS) + f'''      <ForbiddenUpgrade>Upgrade_FR_AIOpeningSilosGiven</ForbiddenUpgrade>
      <ForbiddenUpgrade>Upgrade_FR_CampaignAIBlocked</ForbiddenUpgrade>
    </CreateObject>
    <CreateObject Count="1" Options="IGNORE_COMMANDPOINT_LIMIT" Disposition="LIKE_EXISTING">
      <CreateObject>FR_AIOpeningSilosMarker</CreateObject>
    </CreateObject>
  </ObjectCreationList>''')
    return '\n'.join(out) + '\n'

marker = '''  <UpgradeTemplate id="Upgrade_FR_AIOpeningSilosGiven" Type="PLAYER" BuildCost="0" BuildTime="0s" SkirmishAIHeuristic="IGNORE" Options="DO_NOT_TRANSFER" />
  <UpgradeTemplate id="Upgrade_FSC_SupportCrawlerOrderDeliver" Type="OBJECT" BuildCost="0" BuildTime="0s" SkirmishAIHeuristic="IGNORE" Options="DO_NOT_TRANSFER" />
  <GameObject id="FR_AIOpeningSilosMarker" Side="Neutral" EditorSorting="SYSTEM" KindOf="IMMOBILE UNATTACKABLE NO_COLLIDE NOT_AUTOACQUIRABLE IGNORE_FOR_VICTORY IGNORED_IN_FINDPOSITIONAROUND" CommandPoints="0">
    <Behaviors>
      <GrantUpgradeCreate id="ModuleTag_Grant" UpgradeToGrant="Upgrade_FR_AIOpeningSilosGiven" GiveOnBuildComplete="False" />
      <LifetimeUpdate id="ModuleTag_Lifetime" MinLifetime="1s" MaxLifetime="1s" DeathType="NONE" />
      <DestroyDie id="ModuleTag_Cleanup">
        <DieMuxData DeathTypes="ALL" />
      </DestroyDie>
    </Behaviors>
    <Body>
      <ActiveBody id="ModuleTag_Body" MaxHealth="1" />
    </Body>
  </GameObject>
'''
# every FR_AI_ crawler (whichever AI path created it) seeds the silos once per player
for f in ('GDI', 'NOD'):
    for role in ('Offensive', 'Defensive', 'Support'):
        old = f'      <GrantUpgradeCreate id="ModuleTag_FR_AutoWeapons" UpgradeToGrant="Upgrade_FSC_{f}Weaponized{role}Crawlers" GiveOnBuildComplete="False" />\n'
        replace(AI, old, old + f'      <OCLUpdate id="ModuleTag_FR_AIOpeningSilos" OCL="FR_OCL_AIOpeningSilos{f}" MinDelay="500" MaxDelay="500" Amount="1" />\n')

# ---------------------------------------------------------------- item 4: an AI-only deploy path that does not need the difficulty upgrades
deploy_assets = []
for f in ('GDI', 'NOD'):
    for role in ('Offensive', 'Defensive', 'Support'):
        ctl = f'FR_AIController{f}{role}'
        old = f'''      <ReplaceSelfUpgrade id="ModuleTag_FR_DeployAICrawler" RequiresAllTriggers="False" NewObjectUnpackTime="0s" DisabledDuringUnpack="False" CheckBuildAssistant="False">
        <TriggeredBy>Upgrade_EasyAIMultiPlayer</TriggeredBy>
        <TriggeredBy>Upgrade_MediumAIMultiPlayer</TriggeredBy>
        <TriggeredBy>Upgrade_HardAIMultiPlayer</TriggeredBy>
        <TriggeredBy>Upgrade_EasyAISinglePlayer</TriggeredBy>
        <TriggeredBy>Upgrade_MediumAISinglePlayer</TriggeredBy>
        <TriggeredBy>Upgrade_HardAISinglePlayer</TriggeredBy>
        <ConflictsWith>Upgrade_FR_CampaignAIBlocked</ConflictsWith>
        <ConflictsWith>Upgrade_FSC_FreeCrawlerChosen</ConflictsWith>
        <ReplacementTemplate>FR_AI_FSC_{f}{role}Crawler_{'StructureAircraft' if role == 'Support' else 'Deployed'}</ReplacementTemplate>
      </ReplaceSelfUpgrade>
'''
        new = old.replace('        <TriggeredBy>Upgrade_HardAISinglePlayer</TriggeredBy>\n',
                          '        <TriggeredBy>Upgrade_HardAISinglePlayer</TriggeredBy>\n        <TriggeredBy>Upgrade_BrutalAIMultiPlayer</TriggeredBy>\n        <TriggeredBy>Upgrade_BrutalAISinglePlayer</TriggeredBy>\n')
        new += f'''      <OCLSpecialPower id="ModuleTag_FR_AIDeploy" SpecialPowerTemplate="SpecialPower_FR_AIDeploy{f}{role}" OCL="OCL_FR_AI{f}{role}Crawler" CreateLocation="USE_OWNER_OBJECT" AvailableAtStart="True" />
      <AISpecialPowerUpdate id="ModuleTag_FR_AIUseDeploy" CommandButtonName="Command_FR_AIDeploy{f}{role}" SpecialPowerAIType="SPECIAL_POWER_BUILD_CONYARD" UpdateTime="2s" RandomizeTargetLocation="False" />
      <AISpecialPowerUpdate id="ModuleTag_FR_AIUseDeployReinforce" CommandButtonName="Command_FR_AIDeploy{f}{role}" SpecialPowerAIType="SPECIAL_POWER_REINFORCEMENT" SpecialPowerRadius="300" ReinforceDistance="300" UpdateTime="2s" RandomizeTargetLocation="False" />
'''
        replace(AI, old, new)
        oldset = f'''  <LogicCommandSet id="FR_AIControllerCommands{f}{role}">
    <Cmd>Command_FR_AI{f}{role}Crawler</Cmd>
'''
        replace(AI, oldset, oldset + f'    <Cmd>Command_FR_AIDeploy{f}{role}</Cmd>\n')
        deploy_assets.append(f'''  <SpecialPowerTemplate id="SpecialPower_FR_AIDeploy{f}{role}" TargetType="NONE" ReloadTime="1s" Money="0">
    <GameDependency>
      <ForbiddenUpgrade>Upgrade_FR_CampaignAIBlocked</ForbiddenUpgrade>
      <ForbiddenUpgrade>Upgrade_FSC_FreeCrawlerChosen</ForbiddenUpgrade>
    </GameDependency>
  </SpecialPowerTemplate>
  <LogicCommand id="Command_FR_AIDeploy{f}{role}" Type="SPECIAL_POWER">
    <SpecialPower>SpecialPower_FR_AIDeploy{f}{role}</SpecialPower>
  </LogicCommand>''')

tail = '</AssetDeclaration>'
assert text(AI).rstrip().endswith(tail)
block = ('  <!-- C-36 (tools/author_c36.py): Support Crawler order proxies, AI opening silos, AI deploy powers -->\n'
         + proxy_object('GDIHarvester', PROXY['Command_ConstructGDIHarvester'])
         + proxy_object('GDIMRT', PROXY['Command_ConstructGDIMRT'])
         + marker + silo_assets('GDI') + silo_assets('NOD') + '\n'.join(deploy_assets) + '\n')
s = text(AI); i = s.rstrip().rfind(tail)
edits[AI] = (edits[AI][0], s[:i] + block + s[i:])

# ---------------------------------------------------------------- item 2: pure display/icon fixes
for p, ind in [(S / 'kw-converted/render_GameObject_NODCenturion.xml', '    '), (S / 'assets/GameObject_NODCenturion.xml', '    ')]:
    replace(p, f'{ind}<DisplayUpgrade>Upgrade_NodTechCenterChargedParticleBeam</DisplayUpgrade>\n{ind}<DisplayUpgrade>Upgrade_NodTechCenterChargedParticleBeam</DisplayUpgrade>',
            f'{ind}<DisplayUpgrade>Upgrade_NodTechCenterChargedParticleBeam</DisplayUpgrade>\n{ind}<DisplayUpgrade>Upgrade_FSC_NODElectromagneticPlating</DisplayUpgrade>')
# Button_UpgradeRailGun pointed at TW's PackedImages_012 cell (0,133); KW's own atlas of that name has a sniper rifle
# there. KW's stock record for the same image is PackedImages_022 (133,133), the rail-gun round.
rail = B / 'recovered-native/PackedTextureImage/Button_UpgradeRailGun.xml'
replace(rail, 'Texture="PackedImages_012"', 'Texture="PackedImages_022"')
replace(rail, '''		<Coords
			x="0"
			y="133" />''', '''		<Coords
			x="133"
			y="133" />''')
# Button_PurchaseAvatarInvisibility pointed at TW's PackedImages_007 (1,132); in KW that cell is a padlocked Scrin
# button. KW has no image of that name; its Nod stealth-field icon (PackedImages_016, 67,133) is used instead.
av = B / 'recovered-native/PackedTextureImage/Button_PurchaseAvatarInvisibility.xml'
avs = av.read_text(encoding='utf-8')
assert 'Texture="PackedImages_007"' in avs, avs
replace(av, 'Texture="PackedImages_007"', 'Texture="PackedImages_016"')
m = re.search(r'<Coords\s+x="1"\s+y="132"\s*/>', text(av)); assert m, text(av)
replace(av, m.group(0), m.group(0).replace('x="1"', 'x="67"').replace('y="132"', 'y="133"'))

# ---------------------------------------------------------------- write
sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()
rows = [{'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()]
for p, (o, n) in edits.items():
    E.fromstring(n.encode('utf-8'))  # every edited file must still parse
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files;', len(queue_rows), 'queues')
for r in queue_rows: print(' ', r['queue'], '+', r['added_commands'], '-', r['removed_commands'])
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))  # sources are CRLF
    (F / 'reports/c36-authoring.json').write_text(json.dumps({'tool': 'tools/author_c36.py', 'files': rows}, indent=1))
    (F / 'reports/command-queue-overrides-c36.json').write_text(json.dumps({
        'purpose': 'Reviewed C-36 queue changes (owner, 2026-11-19): Support Crawler reduced vehicle pool in War Factory order, '
                   'the same pool first in the Defensive Crawler; GDI Support Crawler MRT/Harvester through order proxies. '
                   'Chained after command-queue-overrides-057.json by validate_command_queues.py.',
        'overrides': queue_rows}, indent=1))
