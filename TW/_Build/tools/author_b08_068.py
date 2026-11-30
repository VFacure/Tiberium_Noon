"""B-08 (TW 0.1.5, data build compile-112-068): author the source XML for the approved tech-coverage proposal, the owner's
tech-audit decisions, the Air Supremacy removal and the Zone Lancer / Zone Enforcer jump jets.

One-time authoring tool. It edits `_Build/source` in place and asserts the state it starts from, so a second run stops at
the first assert instead of editing twice. Stock objects the source did not override yet are created as override files from
the SageRecover decompile of the shipped 0.1.4 stream (compile-112-067), or, for the Disruption Tower, which no mod stream
holds, from the stock patch-1.7 static stream (the newest stock copy). A decompiled object recompiles to the same decompiled
XML (checked before this tool was written), so the override files differ from the shipped objects only by the edits below;
`verify_b08_068.py` proves that by decompile-and-diff.

    python author_b08_068.py <work>      # <work>/x067/<Type>/<id>.xml and <work>/stockdec/x/GameObject/NODDisruptionTower.xml

Docs: docs/TECH_COVERAGE_IMPLEMENTED.md (what and why, per proposal line), docs/TECH_AUDIT.md.
"""
import re, sys, zlib
from pathlib import Path
from inventory import B

SRC = B / 'source'
WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else None
LOG = []


# ---------------------------------------------------------------------------------------------------------------- helpers
def mid(obj, label):
    """A stable 8-hex module id for a new module (crc32 of object and label), the decompiler's id format."""
    return '%08X' % zlib.crc32(('B08:' + obj + ':' + label).encode())


def src_files():
    """The files mod.xml really compiles (the top-level Arrival/Opening/Exit files are older, unused copies)."""
    inc = re.findall(r'<Include type="all" source="([^"]+)"', (SRC / 'mod.xml').read_text(encoding='utf-8'))
    return [SRC / p for p in inc if (SRC / p).exists()]


def def_re(tag, oid):
    return re.compile(r'<%s\b[^>]*?\bid="%s"' % (tag, re.escape(oid)), re.S)


def find_def(tag, oid):
    pat = def_re(tag, oid)
    key = 'id="%s"' % oid
    hits = []
    for p in src_files():
        t = p.read_text(encoding='utf-8')
        if key in t and pat.search(t):
            hits.append(p)
    return hits


class Obj:
    """One <tag id=...> ... </tag> block inside a source file, edited as text."""

    def __init__(self, tag, oid, path=None):
        self.tag, self.oid = tag, oid
        hits = [path] if path else find_def(tag, oid)
        assert len(hits) == 1, (tag, oid, hits)
        self.path = hits[0]
        self.text = self.path.read_text(encoding='utf-8')
        m = def_re(tag, oid).search(self.text)
        assert m, (tag, oid)
        self.s = m.start()
        self.e = self.text.index('</%s>' % tag, self.s) + len('</%s>' % tag)
        self.blk = self.text[self.s:self.e]
        assert self.blk.count('<%s ' % tag) + self.blk.count('<%s\n' % tag) + self.blk.count('<%s\r' % tag) == 1, (tag, oid, 'nested')

    def save(self):
        self.text = self.text[:self.s] + self.blk + self.text[self.e:]
        self.path.write_text(self.text, encoding='utf-8', newline='')

    def log(self, what):
        LOG.append(f'{self.tag}:{self.oid} [{self.path.relative_to(SRC)}] {what}')

    # modules ---------------------------------------------------------------------------------------------------------
    def modules(self, mtag):
        out, i = [], 0
        while True:
            a = re.compile(r'<%s\b' % mtag).search(self.blk, i)
            if not a:
                return out
            # a module is either self-closing or closed by </mtag>; modules of one tag never nest
            gt = self.blk.index('>', a.start())
            if self.blk[gt - 1] == '/':
                b = gt + 1
            else:
                b = self.blk.index('</%s>' % mtag, a.start()) + len('</%s>' % mtag)
            out.append((a.start(), b))
            i = b

    def add_behaviors(self, xml, what):
        k = self.blk.rindex('</Behaviors>')
        ls = self.blk.rfind('\n', 0, k) + 1
        self.blk = self.blk[:ls] + xml.rstrip('\n') + '\n' + self.blk[ls:]
        self.log('add ' + what)

    def retrigger(self, mtag, old, new, n):
        hits = 0
        for a, b in reversed(self.modules(mtag)):
            m = self.blk[a:b]
            if '<TriggeredBy>%s</TriggeredBy>' % old in m:
                assert m.count('<TriggeredBy>') == 1, (self.oid, mtag, 'several triggers')
                self.blk = self.blk[:a] + m.replace('<TriggeredBy>%s</TriggeredBy>' % old, '<TriggeredBy>%s</TriggeredBy>' % new) + self.blk[b:]
                hits += 1
        assert hits == n, (self.oid, mtag, old, hits, n)
        self.log(f'{mtag} x{n}: TriggeredBy {old} -> {new}')

    def remove_modules(self, mtag, trig, n):
        hits = 0
        for a, b in reversed(self.modules(mtag)):
            if '<TriggeredBy>%s</TriggeredBy>' % trig in self.blk[a:b]:
                ls = self.blk.rfind('\n', 0, a)
                self.blk = self.blk[:ls] + self.blk[b:]
                hits += 1
        assert hits == n, (self.oid, mtag, trig, hits, n)
        self.log(f'remove {n} {mtag} triggered by {trig}')

    def add_display(self, up):
        assert '<DisplayUpgrade>%s</DisplayUpgrade>' % up not in self.blk, (self.oid, up)
        ds = list(re.finditer(r'<DisplayUpgrade>[^<]*</DisplayUpgrade>', self.blk))
        line = '<DisplayUpgrade>%s</DisplayUpgrade>' % up
        if ds:
            e = ds[-1].end()
            ls = self.blk.rfind('\n', 0, ds[-1].start()) + 1
            ind = self.blk[ls:ds[-1].start()]
        else:
            # the schema puts DisplayUpgrade right after CrusherInfo (units) or ProjectedBuildabilityInfo (structures)
            c = re.search(r'<(CrusherInfo|ProjectedBuildabilityInfo)\b', self.blk)
            assert c, (self.oid, 'no CrusherInfo/ProjectedBuildabilityInfo to place the DisplayUpgrade after')
            gt = self.blk.index('>', c.start())
            e = gt + 1 if self.blk[gt - 1] == '/' else self.blk.index('</%s>' % c.group(1), c.start()) + len('</%s>' % c.group(1))
            ls = self.blk.rfind('\n', 0, c.start()) + 1
            ind = self.blk[ls:c.start()]
        self.blk = self.blk[:e] + '\n' + ind + line + self.blk[e:]
        self.log('DisplayUpgrade + ' + up)

    def add_weapon(self, after_template, template, status):
        k = self.blk.index('Template="%s"' % after_template)
        a = self.blk.rfind('<Weapon', 0, k)
        b = self.blk.index('/>', k) + 2
        ls = self.blk.rfind('\n', 0, a) + 1
        ind = self.blk[ls:a]
        old = self.blk[a:b]
        new = old.replace('Template="%s"' % after_template, 'Template="%s"' % template)
        new = re.sub(r'ObjectStatus="[^"]*"', 'ObjectStatus="%s"' % status, new)
        assert new != old
        self.blk = self.blk[:b] + '\n' + ind + new + self.blk[b:]
        self.log(f'weapon {template} (ObjectStatus {status}) next to {after_template}')

    def sub(self, old, new, n=1, what=''):
        assert self.blk.count(old) == n, (self.oid, old, self.blk.count(old), n)
        self.blk = self.blk.replace(old, new)
        self.log(what or f'replace {old!r} -> {new!r}')


# --------------------------------------------------------------------------------------------------------- module texts
def attr_mod(obj, up, modifier):
    return f'''			<AttributeModifierUpgrade
				id="{mid(obj, up)}"
				RequiresAllTriggers="False"
				RequiresAllConflictingTriggers="False"
				Permanent="False"
				WaypointMode="False"
				WaypointModeTerminal="True"
				AttributeModifier="{modifier}">
				<TriggeredBy>{up}</TriggeredBy>
			</AttributeModifierUpgrade>'''


def status_bits(obj, up, status):
    return f'''			<StatusBitsUpgrade
				id="{mid(obj, up + status)}"
				RequiresAllTriggers="False"
				RequiresAllConflictingTriggers="False"
				Permanent="False"
				WaypointMode="False"
				WaypointModeTerminal="True"
				StatusToSet="{status}"
				StatusToClear="">
				<TriggeredBy>{up}</TriggeredBy>
			</StatusBitsUpgrade>'''


# The Terror Drone's own Disruption Modules pair (an InvisibilityUpdate that does not start active, switched on by a
# StealthUpgrade). The tower and the Phantom get the same pair; the tower's version drops MOVING (it never moves).
def disruption_pair(obj, forbidden):
    return f'''			<InvisibilityUpdate
				id="{mid(obj, 'DisruptionInvisibility')}"
				Options=""
				UpdatePeriod="1s"
				BroadcastRange="0"
				OpacityMin="40%"
				OpacityMax="100%">
				<InvisibilityNugget
					ForbiddenConditions="{forbidden}"
					ForbiddenConditionExceptions=""
					ForbiddenWeaponSets=""
					ForbiddenStatus="IS_FIRING_WEAPON USING_ABILITY IS_AIMING_WEAPON SPECIAL_ABILITY_PACKING_UNPACKING_OR_USING"
					CamouflageLevel="0"
					InvisibilityType="STEALTH"
					Options=""
					EnteringStealthFX="FX_NODStealthTransitionOn"
					LeavingStealthFX="FX_NODStealthTransitionOff"
					HintDetectableStates="IS_ATTACKING"
					NoStealthForAttackWindow="0s" />
			</InvisibilityUpdate>
			<StealthUpgrade
				id="{mid(obj, 'DisruptionStealthUpgrade')}"
				RequiresAllTriggers="False"
				RequiresAllConflictingTriggers="False"
				Permanent="False"
				WaypointMode="False"
				WaypointModeTerminal="True">
				<TriggeredBy>Upgrade_NODDisruptionModules</TriggeredBy>
			</StealthUpgrade>'''


# --------------------------------------------------------------------------------------------------------- overrides
OVERRIDES = ['GDIOrca', 'GDIHammerhead', 'GDIFireHawk', 'GDIZoneTrooperSquad', 'GDIZoneTrooper', 'GDIZoneDefender', 'GDICommando',
             'NODBeamCannon', 'NODFlameTank', 'NODSpecterArtillery', 'NODVertigo', 'NODHarvester', 'NODHarvesterPVEGameMode',
             'NODPhantom', 'NODCyborgInfantrySquad', 'NODCyborgInfantry', 'NODReaper', 'AlienBuzzers', 'AlienMechapede']
# The Disruption Tower was planned here as a stock override; it is not: the shipped stream carries Firestorm's own tower, which
# SageRecover cannot decompile (it throws on that asset; the Firestorm recovery has no source for it either), so it cannot be
# edited safely. It stays untouched; DECISIONS.md records the open point.
STOCK_OVERRIDES = []


# Source objects whose source compile is NOT the shipped object: the control compile of these five drops their voice and
# sound lists (AudioArrayVoice / AudioArraySound come out empty), while the shipped 0.1.4 copies, built by an older pipeline,
# have them. Editing the source as it is would silently mute these units. They are rebased first: the object in the source
# file is replaced by the SageRecover decompile of the shipped copy, so the B-08 edit is the only change that travels
# (verify_b08_068.py proves it by decompile-and-diff, as for the stock overrides).
REBASE = ['GDIAirTower', 'NODAvengerTank', 'NODObliterator', 'NODSpiderDrone', 'NODTerrorDrone']


def rebase():
    for oid in REBASE:
        o = Obj('GameObject', oid)
        t = (WORK / 'x067/GameObject' / (oid + '.xml')).read_text(encoding='utf-8')
        m = re.search(r'<GameObject\b.*?</GameObject>', t, re.S)
        assert m and t.count('<GameObject') == 1 and def_re('GameObject', oid).match(m.group(0))
        o.blk = m.group(0)
        o.log('rebased on the decompile of the shipped 0.1.4 object (the source compile had lost its voice/sound lists)')
        o.save()


def make_overrides():
    rebase()
    mod = SRC / 'mod.xml'
    mt = mod.read_text(encoding='utf-8')
    anchor = '    <Include type="all" source="assets/GameObject_GDIAirTower.xml" />\n'
    assert anchor in mt
    new_inc = ''
    for oid in OVERRIDES + STOCK_OVERRIDES:
        assert not find_def('GameObject', oid), (oid, 'already defined in source')
        src = (WORK / 'x067/GameObject' / (oid + '.xml')) if oid in OVERRIDES else (WORK / 'stockdec/x/GameObject' / (oid + '.xml'))
        t = src.read_text(encoding='utf-8')
        assert t.count('<GameObject') == 1 and 'id="%s"' % oid in t
        dst = SRC / 'assets' / ('GameObject_%s.xml' % oid)
        assert not dst.exists(), dst
        dst.write_text(t, encoding='utf-8', newline='')
        inc = '    <Include type="all" source="assets/GameObject_%s.xml" />\n' % oid
        assert inc not in mt
        new_inc += inc
        LOG.append(f'override created: assets/GameObject_{oid}.xml from {"the 067 stream" if oid in OVERRIDES else "the stock patch-1.7 static stream"}')
    mt = mt.replace(anchor, anchor + new_inc)
    mod.write_text(mt, encoding='utf-8', newline='')


def new_weapon(src_id, new_id, edits, src_path=None):
    if src_path is None:
        hits = find_def('WeaponTemplate', src_id)
        src_path = hits[0] if hits else WORK / 'x067/WeaponTemplate' / (src_id + '.xml')
    t = Path(src_path).read_text(encoding='utf-8')
    assert t.count('<WeaponTemplate') == 1, src_path
    t = t.replace('id="%s"' % src_id, 'id="%s"' % new_id).replace('Name="%s"' % src_id, 'Name="%s"' % new_id)
    for old, new in edits:
        assert t.count(old) == 1, (new_id, old)
        t = t.replace(old, new)
    dst = SRC / 'assets' / ('WeaponTemplate_%s.xml' % new_id)
    assert not dst.exists()
    dst.write_text(t, encoding='utf-8', newline='')
    mod = SRC / 'mod.xml'
    mt = mod.read_text(encoding='utf-8')
    anchor = '    <Include type="all" source="assets/GameObject_GDIAirTower.xml" />\n'
    mt = mt.replace(anchor, anchor + '    <Include type="all" source="assets/WeaponTemplate_%s.xml" />\n' % new_id)
    mod.write_text(mt, encoding='utf-8', newline='')
    LOG.append(f'weapon created: assets/WeaponTemplate_{new_id}.xml from {src_id}: {edits}')


# ------------------------------------------------------------------------------------------------------------- the edits
EPP, CA, AA, ISA = 'Upgrade_FSC_NODElectromagneticPlating', 'Upgrade_CyberneticAugmentation', 'Upgrade_AlienAdvancedArticulators', 'Upgrade_IonStormArmor'
ERT, LRF, OVK, RGA, THB = 'Upgrade_GDIEnhancedResonanceTech', 'Upgrade_GDILaserRangeFinderUpgrade', 'Upgrade_GDIOverkill', 'Upgrade_GDIArmoryRailgunTechAccelerator', 'Upgrade_ThermobaricMissiles'
DM = 'Upgrade_NODDisruptionModules'


def give(oid, up, modifier, display=True):
    o = Obj('GameObject', oid)
    assert '<TriggeredBy>%s</TriggeredBy>' % up not in o.blk, (oid, up, 'already wired')
    o.add_behaviors(attr_mod(oid, up, modifier), f'AttributeModifierUpgrade {modifier} <- {up}')
    if display:
        o.add_display(up)
    o.save()


def proposals():
    # G1 Zone Trooper: Rail Accelerators. An accelerated copy of its railgun (firing duration 1.8-2.2 s -> 1.5-1.8 s, damage
    # unchanged, the Predator's ratio), selected by WEAPON_UPGRADED_02 as on the Predator.
    new_weapon('GDIZoneTrooperRailgun', 'GDIZoneTrooperRailgunAccelerated',
               [('<FiringDuration\n\t\t\tMinSeconds="1.8s"\n\t\t\tMaxSeconds="2.2s" />', '<FiringDuration\n\t\t\tMinSeconds="1.5s"\n\t\t\tMaxSeconds="1.8s" />')])
    o = Obj('GameObject', 'GDIZoneTrooper')
    assert 'WEAPON_UPGRADED_02' not in o.blk
    o.add_behaviors(status_bits('GDIZoneTrooper', RGA, 'WEAPON_UPGRADED_02'), 'StatusBitsUpgrade WEAPON_UPGRADED_02 <- Rail Accelerators')
    o.add_weapon('GDIZoneTrooperRailgun', 'GDIZoneTrooperRailgunAccelerated', 'WEAPON_UPGRADED_02')
    o.add_display(RGA); o.save()
    o = Obj('GameObject', 'GDIZoneTrooperSquad'); o.add_display(RGA); o.save()
    # G2 Zone Defender: Resonance Amplifiers (+25% damage, the Zone Raider's modifier on the member).
    give('GDIZoneDefender', ERT, 'AttributeModifier_ImprovedResonanceTech')
    o = Obj('GameObject', 'GDIZoneDefenderSquad'); o.add_display(ERT); o.save()
    # G3 Zone Lancer: Laser Range-Finder (+10% range and vision, the Titan's modifier), on the member and the squad.
    give('FSC_GDIZoneLancer', LRF, 'AttributeModifier_LaserRangeFinderMech')
    give('FSC_GDIZoneLancerSquad', LRF, 'AttributeModifier_LaserRangeFinderMech')
    # G4 Commando (the ion-strike Zone Commando): Laser Range-Finder.
    give('GDICommando', LRF, 'AttributeModifier_LaserRangeFinderMech')
    # G5 Paladin: Overkill. A variant of its laser with +16% damage and a wider blast (1000 -> 1150, radius 8 -> 10, the Orca
    # Mk IV's Overkill ratio), selected by WEAPON_UPGRADED_01.
    new_weapon('FSC_GDIPaladinLaserEmitter', 'FSC_GDIPaladinLaserEmitter_Overkill', [('Damage="1000"', 'Damage="1150"'), ('Radius="8"', 'Radius="10"')])
    o = Obj('GameObject', 'FSC_GDIPaladin')
    assert 'WEAPON_UPGRADED_01' not in o.blk
    o.add_behaviors(status_bits('FSC_GDIPaladin', OVK, 'WEAPON_UPGRADED_01'), 'StatusBitsUpgrade WEAPON_UPGRADED_01 <- Overkill')
    o.add_weapon('FSC_GDIPaladinLaserEmitter', 'FSC_GDIPaladinLaserEmitter_Overkill', 'WEAPON_UPGRADED_01')
    o.add_display(OVK); o.save()
    # G6 Support Crawler, option A: the _HEATFS rockets (RIDER1 on the vehicle, RIDERLESS on the deployed forms) and their
    # upgrade sound move from Weaponized Support Crawlers to Thermobaric Missiles. Weaponized alone fires the base rockets.
    o = Obj('GameObject', 'FSC_GDISupportCrawler')
    _g6(o, 'RIDER1'); o.add_display(THB); o.save()
    for oid in ('FSC_GDISupportCrawler_StructureAircraft', 'FR_AI_FSC_GDISupportCrawler_StructureAircraft'):
        o = Obj('GameObject', oid); _g6(o, 'RIDERLESS'); o.add_display(THB); o.save()
    # N1-N4 Electromagnetic Plating (ARMOR 80%, RESIST_EMP 100%).
    for oid in ('NODAvengerTank', 'NODBeamCannon', 'NODFlameTank', 'NODSpecterArtillery', 'NODSpiderDrone', 'NODVertigo',
                'NODHarvester', 'NODHarvesterPVEGameMode', 'NODTerrorDrone', 'FSC_NODDefensiveCrawler', 'FSC_NODDefensiveCrawler_Deployed',
                'FR_AI_FSC_NODDefensiveCrawler_Deployed', 'NODPhantom'):
        give(oid, EPP, 'FSC_AttributeModifier_NODEPPlatingArmorEffect')
    # N4 Phantom: Disruption Modules, the Terror Drone's stealth pair (stealthed while not moving or firing). It sits beside
    # the Phantom's Cloaking Field pair exactly as the Terror Drone's two pairs do.
    o = Obj('GameObject', 'NODPhantom')
    o.add_behaviors(disruption_pair('NODPhantom', 'REALLYDAMAGED PREATTACK_A FIRING_A FIRING_OR_PREATTACK_A RELOADING_A MOVING USING_WEAPON_A'),
                    'InvisibilityUpdate + StealthUpgrade <- Disruption Modules')
    o.add_display(DM); o.save()
    # N5 Cybernetic Augmentation (SPEED 115%, ARMOR 85%), on squads and members as on the Militant Squad.
    for oid in ('NODCyborgInfantrySquad', 'NODCyborgInfantry', 'NODReaper', 'NODObliterator', 'FSC_NODTemplarSquad', 'FSC_NODTemplar'):
        give(oid, CA, 'AttributeModifier_CyberneticAugmentation')
    # S1 Buzzers: Advanced Articulators (SPEED 150%). S2 Mechapede: Ionizing Hulls (ARMOR 85%).
    give('AlienBuzzers', AA, 'AttributeModifier_AdvancedArticulators')
    give('AlienMechapede', ISA, 'AttributeModifier_IonStormArmor')


def _g6(o, status):
    hits = 0
    for a, b in reversed(o.modules('StatusBitsUpgrade')):
        m = o.blk[a:b]
        if 'StatusToSet="%s"' % status in m and '<TriggeredBy>Upgrade_FSC_GDIWeaponizedSupportCrawlers</TriggeredBy>' in m:
            o.blk = o.blk[:a] + m.replace('Upgrade_FSC_GDIWeaponizedSupportCrawlers', THB) + o.blk[b:]; hits += 1
    assert hits == 1, (o.oid, status, hits)
    hits = 0
    for a, b in reversed(o.modules('AudioLoopUpgrade')):
        m = o.blk[a:b]
        if 'FSC_GDI_HEATFSMissiles_Upgrade' in m and '<TriggeredBy>Upgrade_FSC_GDIWeaponizedSupportCrawlers</TriggeredBy>' in m:
            o.blk = o.blk[:a] + m.replace('Upgrade_FSC_GDIWeaponizedSupportCrawlers', THB) + o.blk[b:]; hits += 1
    assert hits <= 1, (o.oid, hits)
    o.log(f'G6: StatusBitsUpgrade {status} (+{hits} HEATFS upgrade sound) TriggeredBy Weaponized Support Crawlers -> Thermobaric Missiles')


def disruption_modules():
    # Owner decision 5: make Disruption Modules real. Harvester and Terror Drone: their existing stealth pair waited for
    # Upgrade_ActivateDisruptionModule, which nothing grants; it now answers the researched tech.
    for oid in ('NODHarvester', 'NODHarvesterPVEGameMode', 'NODTerrorDrone'):
        o = Obj('GameObject', oid); o.retrigger('StealthUpgrade', 'Upgrade_ActivateDisruptionModule', DM, 1); o.save()


def air_supremacy():
    for oid in ('GDIOrca', 'GDIFireHawk', 'GDIHammerhead'):
        o = Obj('GameObject', oid)
        o.remove_modules('SubObjectsUpgrade', 'Upgrade_AirSupremacyDummyUpgrade', 1)
        o.remove_modules('ModelConditionUpgrade', 'Upgrade_GDIAirSupremacy', 1)
        o.remove_modules('LevelUpUpgrade', 'Upgrade_AirSupremacyLevelup', 1)
        if oid != 'GDIHammerhead':
            o.sub('\n\t\t\t\tAILuaEventsList="GenericGDIAirSupremacyAircraftFunctions"', '', 1, 'AILuaEventsList GenericGDIAirSupremacyAircraftFunctions removed (it only served Air Supremacy)')
        o.save()
    o = Obj('GameObject', 'GDIAirTower'); o.remove_modules('SubObjectsUpgrade', 'Upgrade_GDIAirSupremacy', 1); o.save()
    o = Obj('LogicCommandSet', 'GDIAirTowerCommandSet')
    o.sub(re.search(r'\s*<Cmd>Command_PurchaseUpgradeGDIAirSupremacy</Cmd>', o.blk).group(0), '', 1, 'Cmd Command_PurchaseUpgradeGDIAirSupremacy removed')
    o.save()
    p = SRC / 'assets/UnitAbilityButtonTemplateStore_UnitAbilityButtonTemplateStore_FS.xml'
    t = p.read_text(encoding='utf-8')
    m = re.search(r'\n[ \t]*<PlayerUpgradeButton Id="Command_PurchaseUpgradeGDIAirSupremacy">.*?</PlayerUpgradeButton>', t, re.S)
    assert m and t.count('GDIAirSupremacy') == 4 and 'GDIAirSupremacy' not in t.replace(m.group(0), '')
    p.write_text(t.replace(m.group(0), ''), encoding='utf-8', newline='')
    LOG.append('button store: PlayerUpgradeButton Command_PurchaseUpgradeGDIAirSupremacy removed')
    scripts_text(SRC / 'data/scripts')


def scripts_text(folder):
    """The Lua side of Air Supremacy. Applied to the source and (by build_b08_068) to the shipped bytes, line endings kept."""
    p = Path(folder) / 'scriptevents.xml'
    t = p.read_bytes().decode('utf-8')
    for pat in (r'\r?\n[ \t]*<ModelConditionEvent Name="OnAirSupremacyUpgraded">\r?\n[^\n]*\r?\n[ \t]*</ModelConditionEvent>',
                r'\r?\n[ \t]*<EventList Name="GenericGDIAirSupremacyAircraftFunctions" Inherit="BaseScriptFunctions">\r?\n[^\n]*\r?\n[^\n]*\r?\n[ \t]*</EventList>',
                r'\r?\n[ \t]*<EventHandler EventName="OnAirSupremacyUpgraded" ScriptFunctionName="OnGDIAirSupremacyPurchased" DebugSingleStep="false" />'):
        ms = list(re.finditer(pat, t))
        assert len(ms) == 1, pat
        t = t[:ms[0].start()] + t[ms[0].end():]
    assert 'AirSupremacy' not in t
    p.write_bytes(t.encode('utf-8'))
    p = Path(folder) / 'scripts.lua'
    t = p.read_bytes().decode('latin1')
    for pat in (r'\r?\n\tObjectGrantUpgrade\(self, "Upgrade_AirSupremacyDummyUpgrade"\)(?=\r?\nend\r?\n\r?\nfunction OnGDIAircraftCreated)',
                r'\r?\nfunction OnGDIAircraftCreated\(self\)\r?\n\tObjectGrantUpgrade\(self, "Upgrade_AirSupremacyDummyUpgrade"\)\r?\nend\r?\n',
                r'\r?\nfunction OnGDIAirSupremacyPurchased\(self\)\r?\n\tObjectGrantUpgrade\(self, "Upgrade_AirSupremacyLevelup"\)\r?\nend\r?\n'):
        ms = list(re.finditer(pat, t))
        assert len(ms) == 1, pat
        t = t[:ms[0].start()] + t[ms[0].end():]
    assert 'AirSupremacy' not in t and 'OnGDIAircraftCreated' not in t
    p.write_bytes(t.encode('latin1'))
    LOG.append(f'{folder.name}: event OnAirSupremacyUpgraded, event list GenericGDIAirSupremacyAircraftFunctions, the Hammerhead handler, '
               'Lua OnGDIAircraftCreated and OnGDIAirSupremacyPurchased, the dummy grant in OnGDIHammerheadCreated removed')


def main():
    assert WORK, __doc__
    make_overrides()
    proposals()
    disruption_modules()
    air_supremacy()
    import jumpjets_b08
    jumpjets_b08.main(Obj, LOG, WORK, SRC, find_def)
    out = B / 'reports/author-b08-068.txt'
    out.write_text('\n'.join(LOG) + '\n', encoding='utf-8')
    print('\n'.join(LOG))


if __name__ == '__main__':
    main()
