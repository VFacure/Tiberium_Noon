"""Proof for compile-112-067 (B-07): only the nine intended assets and the intended strings changed.

1. Stream: 066 and 067 hold the same assets in the same order; exactly the nine assets of build_b07_067.WANT differ.
2. Decompile: SageRecover decompiles each of the nine in 066 and 067; the XML diff is exactly the intended change
   (command lists, the two silo nuggets, the Centurion's second DisplayUpgrade) and nothing else.
3. Strings: data/mod.str has the same keys; exactly the keys build_b07_067 edits differ, and each differs only by the
   added lines and the "(Tank Armory)" -> "(Tech Center)" corrections.
4. Archive: every entry except data/mod.* and data/mod_l.* is byte-identical to 066 (build-b07-067.json).
Writes reports/verify-b07-067.json; exit 1 on a failure.
"""
import difflib, json, re, sys
from inventory import B
from stream_io import load, key
import os, shutil, subprocess, tempfile, zipfile
from pathlib import Path
from stream_io import write
from verify_balance_066 import norm, REFS, R


def decompile(asset, stream):
    """Decompile one asset; the whole stream it came from is passed as a reference so mod asset names resolve."""
    d = tempfile.mkdtemp(prefix='b07_')
    try:
        os.makedirs(d + '/mini'); os.makedirs(d + '/xml')
        write(d + '/mini/mod.manifest', [asset])
        n = asset['name']
        (Path(d) / 'in.tsv').write_text(n + chr(9) + n.replace(':', '/') + '.xml' + chr(10))
        args = [str(R / 'SageRecover.exe'), str(R / 'Games/Tiberium Wars.xml')] + [d + '/mini/mod.' + e for e in ('manifest', 'bin', 'imp', 'relo')] + [d + '/in.tsv', d + '/xml'] + REFS + [str(stream)]
        subprocess.run(args, capture_output=True, text=True, cwd=str(R), check=True)
        z = zipfile.ZipFile(d + '/xml.zip')
        return z.read(z.namelist()[0]).decode('utf-8', 'replace').replace(chr(13) + chr(10), chr(10))
    finally:
        shutil.rmtree(d, ignore_errors=True)
import build_b07_067 as bb

checks, failed = [], []


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:3000]})
    if not ok: failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:600], flush=True)


GDI_POOL = ['Command_ConstructGDIFalcon', 'Command_ConstructGDIPredator', 'Command_ConstructGDIHarvester', 'Command_ConstructGDIMCV', 'Command_ConstructGDIMRT']
NOD_POOL = ['Command_ConstructNODAttackBike', 'Command_ConstructNODScorpionBuggy', 'Command_ConstructNODRaiderTank', 'Command_ConstructNODHarvester', 'Command_ConstructNODMCV']


def cmds(x): return re.findall(r'<Cmd>([^<]+)</Cmd>', x)


def main():
    NEWM, OLDM = B / 'compile-112-067/release-root/data/mod.manifest', B / 'compile-112-066/release-root/data/mod.manifest'
    _, new = load(NEWM); _, old = load(OLDM)
    chk('same asset count and order in the 066 and 067 streams', [key(a) for a in new] == [key(a) for a in old], (len(new), len(old)))
    diff = sorted(a['name'] for a, o in zip(new, old) if any(a[f] != o[f] for f in ('bin', 'imp', 'relo', 'references', 'type_hash', 'instance_hash')))
    chk('exactly the nine B-07 assets differ', diff == bb.WANT, diff)
    O = {a['name']: a for a in old}; N = {a['name']: a for a in new}
    X = {n: (decompile(O[n], OLDM), decompile(N[n], NEWM)) for n in bb.WANT}
    # command sets
    wf_g = cmds(decompile(O['LogicCommandSet:GDIWarFactoryCommandSet'], OLDM)); wf_n = cmds(decompile(O['LogicCommandSet:NODWarmechFacilityCommandSet'], OLDM))
    chk('War Factory order of the GDI pool is Falcon, Predator, Harvester, MCV, MRT', [c for c in wf_g if c in GDI_POOL] == GDI_POOL, wf_g)
    chk('War Factory order of the Nod pool is Attack Bike, Scorpion Buggy, Raider Tank, Harvester, MCV', [c for c in wf_n if c in NOD_POOL] == NOD_POOL, wf_n)
    for side, pool in (('GDI', GDI_POOL), ('NOD', NOD_POOL)):
        for pre in ('', 'FR_AI_'):
            n = f'LogicCommandSet:{pre}FSC_{side}DefensiveCrawler_DeployedCommandSet'
            o, w = cmds(X[n][0]), cmds(X[n][1])
            chk(f'{n}: the pool comes first in War Factory order, the rest keeps its order, nothing lost',
                w[:5] == pool and w[5:] == [c for c in o if c not in pool] and set(o) <= set(w), {'old': o, 'new': w})
    for pre in ('', 'FR_AI_'):
        n = f'LogicCommandSet:{pre}FSC_GDISupportCrawler_StructureAircraftCommandSet'
        o, w = cmds(X[n][0]), cmds(X[n][1])
        chk(f'{n}: same commands, pool in War Factory order, aircraft and the rest unchanged',
            sorted(o) == sorted(w) and [c for c in w if c in GDI_POOL] == GDI_POOL and [c for c in w if c not in GDI_POOL] == [c for c in o if c not in GDI_POOL], {'old': o, 'new': w})
    # OCLs
    for side in ('GDI', 'NOD'):
        n = f'ObjectCreationList:FR_OCL_SelectInitialCrawler{side}'
        o, w = X[n]
        blocks = re.findall(r'<CreateObject\s[^>]*?>.*?</CreateObject>\s*</CreateObject>|<CreateObject\b(?:(?!<CreateObject\b).)*?<ForbiddenUpgrade>.*?</CreateObject>', w, re.S)
        silo = f'{side}TiberiumSilo'
        nug = re.split(r'(?=<CreateObject\s+PutInContainer)', w)[1:]
        old_nug = re.split(r'(?=<CreateObject\s+PutInContainer)', o)[1:]
        ok = len(nug) == 3 and len(old_nug) == 1 and norm(nug[2]) == norm(old_nug[0])
        for k, y in ((0, '75'), (1, '-75')):
            t = nug[k] if len(nug) > k else ''
            ok &= (f'<CreateObject>{silo}</CreateObject>' in t and 'x="-110"' in t and f'y="{y}"' in t and 'Count="1"' in t
                   and 'Options=""' in t and t.count('<ForbiddenUpgrade>') == 2 and 'Upgrade_FSC_FreeCrawlerChosen' in t and 'Upgrade_FR_CampaignAIBlocked' in t)
        chk(f'{n}: two {silo} nuggets (offsets -110,+75 and -110,-75, same two gates, no IGNORE_ALL_OBJECTS) before the unchanged crawler nugget', ok, w[-3000:])
    # Centurion
    o, w = X['GameObject:FSC_NODCenturion']
    d = [l for l in difflib.unified_diff(norm(o), norm(w), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    chk('FSC_NODCenturion: the only XML change is the second DisplayUpgrade, CPB -> Electromagnetic Plating',
        d == ['-<DisplayUpgrade>Upgrade_NodTechCenterChargedParticleBeam</DisplayUpgrade>', '+<DisplayUpgrade>Upgrade_FSC_NODElectromagneticPlating</DisplayUpgrade>'], d)
    # strings
    def entries(p):
        t = p.read_bytes().decode('latin1')
        return [(m.group(1), m.group(2)) for m in re.finditer(r'(?m)^([A-Za-z0-9_]+:[A-Za-z0-9_]+)\r?\n"((?:[^"]|"")*)"', t)]
    lo, ln = entries(B / 'compile-112-066/release-root/data/mod.str'), entries(B / 'compile-112-067/release-root/data/mod.str')
    chk('data/mod.str: the same keys in the same order (duplicates included)', [k for k, _ in lo] == [k for k, _ in ln], (len(lo), len(ln)))
    pairs = [(k, a, b) for (k, a), (_, b) in zip(lo, ln)]
    changed = sorted({k for k, a, b in pairs if a != b})
    text_keys = {k for k, _, _ in bb.TEXT}
    swap_keys = {k for k, a, _ in pairs if any(bb.BUL + x in a for x in bb.TANK_TO_TECH)}
    chk('data/mod.str: exactly the edited keys differ', set(changed) == text_keys | swap_keys, sorted(set(changed) ^ (text_keys | swap_keys)))
    ok = True; bad = []
    for k, a, b in pairs:
        if a == b: continue
        for x in bb.TANK_TO_TECH: a = a.replace(bb.BUL + x, bb.BUL + x.replace('(Tank Armory)', '(Tech Center)'))
        # remove the added lines from the new text: what remains must equal the corrected old text
        for kk, kind, pl in bb.TEXT:
            if kk == k:
                line = pl if isinstance(pl, str) else pl[0]
                b = b.replace(bb.BUL + line, '', 1)
        b = b.replace('\\nUpgrades:\\nUnlocks', '\\nUpgrades:\\nUnlocks')
        if a != b and not (a.replace(bb.BUL + 'None', '') == b and b.endswith('Upgrades:')):
            ok = False; bad.append(k)
    chk('each changed string differs only by its added lines and the Tank Armory -> Tech Center corrections', ok, bad)
    rep = json.loads((B / 'reports/build-b07-067.json').read_text())
    chk('archive: only data/mod.* and data/mod_l.* entries differ from 066',
        all(e.startswith(('data/mod.', 'data/mod_l.')) for e in rep['entries_changed']) and rep['other_entries_byte_identical'] == rep['entries'] - len(rep['entries_changed']))
    out = {'build': 'compile-112-067', 'passed': not failed, 'failed': failed, 'checks': checks}
    (B / 'reports/verify-b07-067.json').write_text(json.dumps(out, indent=1))
    print(len(checks), 'checks;', 'ALL PASSED' if not failed else f'FAILED: {failed}')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
