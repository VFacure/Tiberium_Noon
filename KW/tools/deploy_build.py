"""Promote a verified KW build to KW/build/ and deploy it to the owner's KW Mods folder.

    python tools/deploy_build.py <build-name>        e.g. compile-noon-001

Refuses while Kane's Wrath runs. Writes KW/build/Tiberium_Noon.big, "Tiberium Noon_<version>.skudef", SHA256SUMS and
build-report.json, then copies the two release files into
Documents/Command & Conquer 3 Kane's Wrath/Mods/Tiberium_Noon/ (a .pending copy, hash-checked, then renamed).
A previous deployment there is kept as *.rollback first. Records reports/deployment-<version>.json.
Rollback: delete the Tiberium_Noon Mods folder (first install) or restore the *.rollback files.
"""
import sys, json, shutil, hashlib, subprocess, datetime, os
from pathlib import Path

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
MODS = Path.home() / "Documents/Command & Conquer 3 Kane's Wrath/Mods/Tiberium_Noon"
SKUDEF = b'mod-game 1.2\r\nadd-big Tiberium_Noon.big\r\n'
# The launcher reads the skudef file name as <mod name>_<mod version>, so the name holds no underscore.
def skudef_name(version): return f'Tiberium Noon_{version}.skudef'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 22), b''):
            h.update(c)
    return h.hexdigest()


def game_running():
    out = subprocess.run(['tasklist'], capture_output=True, text=True).stdout.lower()
    return any(n in out for n in ['cnc3ep1', 'cnc3game', 'cnc3.exe'])


def place(src, dst):
    pend = dst.with_name(dst.name + '.pending')
    shutil.copyfile(src, pend)
    assert sha(pend) == sha(src), dst
    os.replace(pend, dst)


def main():
    name = sys.argv[1]
    version = json.loads((F / 'branding.json').read_text(encoding='utf-8'))['version']
    src = B / 'ai-candidates' / (name + '.big')
    pkg = json.loads((B / 'reports/package-validation.json').read_text())
    assert src.is_file() and sha(src) == pkg['sha256'], 'build does not match its package record'
    if game_running():
        raise SystemExit('Kane\'s Wrath is running: not deploying. Try again when the game is closed.')
    sku = skudef_name(version)
    out = F / 'build'; out.mkdir(exist_ok=True)
    for old in out.glob('*.skudef'):
        if old.name != sku: old.unlink()
    place(src, out / 'Tiberium_Noon.big')
    (out / sku).write_bytes(SKUDEF)
    big_sha, sku_sha = sha(out / 'Tiberium_Noon.big'), sha(out / sku)
    (out / 'SHA256SUMS').write_text(f'{big_sha}  Tiberium_Noon.big\n{sku_sha}  {sku}\n', encoding='ascii')
    (out / 'build-report.json').write_text(json.dumps({'build': name, 'version': version, 'sha256': big_sha,
                                                       'bytes': (out / 'Tiberium_Noon.big').stat().st_size,
                                                       'skudef_sha256': sku_sha}, indent=1))
    MODS.mkdir(parents=True, exist_ok=True)
    rollback = []
    # An older skudef (another version, or the old Tiberium_Noon.skudef) would list the mod twice in the launcher.
    for old in MODS.glob('*.skudef'):
        if old.name != sku: os.replace(old, old.with_name(old.name + '.rollback')); rollback.append(old.name + '.rollback')
    for n in ['Tiberium_Noon.big', sku]:
        if (MODS / n).exists():
            shutil.copyfile(MODS / n, MODS / (n + '.rollback')); rollback.append(n + '.rollback')
        place(out / n, MODS / n)
    installed = {n: sha(MODS / n) for n in ['Tiberium_Noon.big', sku]}
    assert installed == {'Tiberium_Noon.big': big_sha, sku: sku_sha}
    rep = {'build': name, 'version': version, 'deployed_at': datetime.datetime.now().astimezone().isoformat(),
           'target': str(MODS), 'installed_sha256': installed, 'previous_kept_as': rollback,
           'other_mods_untouched': True,
           'rollback': 'delete the Tiberium_Noon folder in Mods' if not rollback else 'rename the *.rollback files back'}
    (F / 'reports' / f'deployment-{version}.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
