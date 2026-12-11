"""Deploy build/ to the owner's TW mod folder, keeping exactly one rollback.

    python tools/deploy.py            # deploy build/Tiberium_Noon.big and its skudef, write reports/deployment-<version>.json
    python tools/deploy.py --plan     # print what would be replaced and deleted, change nothing

Steps: refuse while the game runs; the installed files become the one rollback in Tiberium_Noon_Rollback (the previous rollback
there is deleted, logged with its size); copy the build; verify every copy by sha256 against build/SHA256SUMS. Rollback: close the
game and copy the files from Tiberium_Noon_Rollback back into Mods/Tiberium_Noon (and delete the newer skudef).
"""
import datetime, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import Rebuild_Tiberium_Noon as R  # noqa: E402

DOCS = Path(os.environ['USERPROFILE']) / 'Documents' / 'Command & Conquer 3 Tiberium Wars'
MOD = DOCS / 'Mods' / 'Tiberium_Noon'
RB = DOCS / 'Tiberium_Noon_Rollback'
FILES = [R.BIG_NAME, R.SKUDEF_NAME]
GAME = ('cnc3game.dat', 'cnc3.exe', 'cnc3ep1.dat', 'cnc3ep1.exe')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(8 << 20), b''): h.update(c)
    return h.hexdigest()


def game_running():
    out = subprocess.run(['tasklist', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout.lower()
    return [g for g in GAME if f'"{g}"' in out]


def main():
    plan = '--plan' in sys.argv
    sums = {l.split(None, 1)[1].strip().lstrip('*'): l.split()[0] for l in (R.OUT / 'SHA256SUMS').read_text().splitlines() if l.strip()}
    for f in FILES: assert sha(R.OUT / f) == sums[f], f'build/{f} does not match build/SHA256SUMS'
    installed = {f: (MOD / f).stat().st_size for f in FILES if (MOD / f).exists()}
    old_rb = {f: (RB / f).stat().st_size for f in FILES if (RB / f).exists()}
    print('install  ', MOD); print('rollback ', RB)
    print('delete (previous rollback):', old_rb, 'freed', sum(old_rb.values()), 'B')
    print('move to rollback (installed now):', installed)
    if plan: return
    running = game_running()
    assert not running, f'the game is running ({running}); close it first'
    prev = {f: sha(MOD / f) for f in installed}
    RB.mkdir(exist_ok=True)
    deleted = []
    for f, n in old_rb.items():
        (RB / f).unlink(); deleted.append({'path': str(RB / f), 'bytes': n})
    for f in installed: shutil.move(str(MOD / f), str(RB / f))
    for f in installed:
        assert sha(RB / f) == prev[f], f'rollback copy of {f} differs'
    # An older skudef (another version, or the old Tiberium_Noon.skudef) would list the mod twice in the launcher:
    # it goes to the rollback folder, replacing any stale skudef kept there.
    for p in RB.glob('*.skudef'):
        if p.name not in FILES: deleted.append({'path': str(p), 'bytes': p.stat().st_size}); p.unlink()
    for p in MOD.glob('*.skudef'):
        if p.name not in FILES: shutil.move(str(p), str(RB / p.name))
    MOD.mkdir(parents=True, exist_ok=True)
    for f in FILES: shutil.copyfile(R.OUT / f, MOD / f)
    got = {f: sha(MOD / f) for f in FILES}
    assert all(got[f] == sums[f] for f in FILES), 'installed copy differs from the build'
    rep = {'version': R.VERSION, 'deployed': datetime.date.today().isoformat(), 'folder': 'Documents/Command & Conquer 3 Tiberium Wars/Mods/Tiberium_Noon',
           'game_running_at_deploy': False,
           'files': {f: {'bytes': (MOD / f).stat().st_size, 'sha256': got[f], 'equals_build': True} for f in FILES},
           'rollback': {'folder': 'Documents/Command & Conquer 3 Tiberium Wars/Tiberium_Noon_Rollback', 'files': {f: {'sha256': prev[f]} for f in prev},
                        'how': 'Close the game, then copy the two files from Tiberium_Noon_Rollback back over the files in Mods/Tiberium_Noon.'},
           'deleted_previous_rollback': deleted, 'freed_bytes': sum(d['bytes'] for d in deleted), 'game_folder_touched': False}
    out = HERE / 'reports' / f'deployment-{R.VERSION}.json'
    out.write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
