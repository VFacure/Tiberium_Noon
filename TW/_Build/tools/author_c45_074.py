"""C-45 (TW 0.1.11, data build compile-112-074): the six spells the owner wants back, authored into _Build/source (docs/SPELL_PARITY.md).

One-time authoring tool. Run from a clean source tree (`sh b12_reset.sh` restores it):

    python author_c45_074.py

  Seed Tiberium, Tiberium Vein Detonation   buttons on NODTiberiumLiquidationFacilityCommandSet (the modules are on the structure)
  Ichor Seed (Scrin)                        button on AlienReactorCommandSet (module on the structure)
  Cloaking Field (Nod)                      button on NODTechAssemblyPlantCommandSet (module on the structure)
  Signature Generator (Nod Venom)           the two stock modules back on NODVenom (from the stock 1.9 decompile), its button on NODVenomCommandSet
                                            and its research on NODTechAssemblyPlantCommandSet
  Reconstruction Drones (Scrin)             the stock OCLSpecialPower module back on AlienGateway (template, command and OCL still exist)
Not restored, by the owner's order: Rift, Avatar Commandeer, GDI powers, anything subfaction-only.
Every asset is based on the decompile of the shipped stream (b12_lib's 'merged' folder), so only the edit travels. The log of every
touched asset is written to reports/author-c45-074.txt, the build tool's input is reports/author-c45-074.json.
"""
import json, re, sys, os
from b12_lib import *
import b12_lib as L
from inventory import B

STOCK = WORK / 'dstock'      # stock TW 1.9 decompile (read-only)
CHANGES = {}                 # set -> (before, after) for the docs and the parity validator


def cs_edit(name, fn):
    t = merged_text('LogicCommandSet', name)
    old = cs_cmds(t); new = fn(list(old)); assert new != old, name
    put('LogicCommandSet', name, cs_with(t, new), 'C-45 spell buttons')
    CHANGES[name] = {'before': old, 'after': new}


def before(anchor, *cmds):
    def f(lst):
        for c in cmds: assert c not in lst, c
        i = lst.index(anchor); return lst[:i] + list(cmds) + lst[i:]
    return f


def module_text(path, tag, tmpl):
    s = Path(path).read_text(encoding='utf-8')
    m = re.search(r'<%s\b[^>]*SpecialPowerTemplate="%s"[^>]*?(/>|>)' % (tag, re.escape(tmpl)), s); assert m, (tag, tmpl, path)
    end = m.end() if m.group(1) == '/>' else s.index('</%s>' % tag, m.end()) + len('</%s>' % tag)
    return s[m.start():end]


def add_modules(t, snippet):
    i = t.rindex('</Behaviors>'); j = t.rfind('\n', 0, i)
    assert t[j + 1:i].strip() == '', 'unexpected </Behaviors> placement'
    return t[:j + 1] + snippet + t[j + 1:]


def indent(x):
    return '\t\t' + re.sub(r'\n\s*', '\n\t\t\t', x.strip()) + '\n'


def main():
    r = L.git('status', '--porcelain', '--', 'TW/_Build/source'); assert r.returncode == 0 and not r.stdout.strip(), ('_Build/source is not clean:\n' + r.stdout[:400])
    cs_edit('NODTiberiumLiquidationFacilityCommandSet', before('Command_TogglePower', 'Command_TiberiumFacilitySeedTiberium', 'Command_ChemicalPlantTibVeinDetonation'))
    cs_edit('AlienReactorCommandSet', before('Command_TogglePower', 'Command_AlienSeedTiberium'))
    cs_edit('NODTechAssemblyPlantCommandSet', before('Command_TogglePower', 'Command_CloakingField', 'Command_UpgradeNODSignatureGenerator'))
    cs_edit('NODVenomCommandSet', lambda l: (l.insert(l.index('Command_ActivateVenomStealth') + 1, 'Command_NODSignatureGenerator'), l)[1])
    sv = STOCK / 'GameObject/NODVenom.xml'
    unp = module_text(sv, 'UnpauseSpecialPowerUpgrade', 'NODSignatureGenerator'); hack = module_text(sv, 'RadarHackSpecialPower', 'NODSignatureGenerator')

    def venom(t):
        assert 'NODSignatureGenerator' not in t, 'Venom already has it'
        return add_modules(t, indent(unp) + indent(hack))
    edit('GameObject', 'NODVenom', venom, 'C-45 Signature Generator modules back on the Nod Venom')
    gw = module_text(STOCK / 'GameObject/AlienGateway.xml', 'OCLSpecialPower', 'SpecialPowerAlienRepairDrones')

    def gateway(t):
        assert 'SpecialPowerAlienRepairDrones' not in t, 'Gateway already has it'
        return add_modules(t, indent(gw))
    edit('GameObject', 'AlienGateway', gateway, 'C-45 Reconstruction Drones module back on the Scrin Gateway')
    out = {'removed': [], 'text_edits': {}, 'text_delete': [], 'binary': [], 'queue_sets_changed': CHANGES, 'doc': L.LOG}
    (B / 'reports').mkdir(exist_ok=True)
    (B / 'reports/author-c45-074.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    (B / 'reports/author-c45-074.txt').write_text('\n'.join(L.LOG) + '\n', encoding='utf-8')
    print(len(L.LOG), 'source edits'); print('\n'.join(L.LOG))


if __name__ == '__main__':
    main()
