import sys, json, shutil, datetime, hashlib
sys.path.insert(0, 'tools'); sys.path.insert(0, '.')
import deploy as D
R = D.R
sums = {l.split()[1].lstrip('*'): l.split()[0] for l in (R.OUT / 'SHA256SUMS').read_text().splitlines() if l.strip()}
assert not D.game_running()
prev = json.loads('{"Tiberium_Noon.big": "aa720ef32176324a03365a985f00059aef6f500006c508f9be2e0e6b69c08f30", "Tiberium_Noon.skudef": "50e21b2ec035d9f9c96d50f6b8790bfe4b831f909fe92e1b59a86c476fd33567"}')
for f in D.FILES:
    assert D.sha(D.RB / f) == prev[f], 'rollback is not 0.1.8'
    shutil.copyfile(R.OUT / f, D.MOD / f)
got = {f: D.sha(D.MOD / f) for f in D.FILES}
assert all(got[f] == sums[f] for f in D.FILES)
rep = {'version': R.VERSION, 'deployed': datetime.date.today().isoformat(), 'folder': 'Documents/Command & Conquer 3 Tiberium Wars/Mods/Tiberium_Noon', 'game_running_at_deploy': False,
       'files': {f: {'bytes': (D.MOD / f).stat().st_size, 'sha256': got[f], 'equals_build': True} for f in D.FILES},
       'rollback': {'folder': 'Documents/Command & Conquer 3 Tiberium Wars/Tiberium_Noon_Rollback', 'files': {f: {'sha256': prev[f]} for f in D.FILES}, 'how': 'Close the game, then copy the two files from Tiberium_Noon_Rollback back over the files in Mods/Tiberium_Noon.'},
       'note': 'the first deploy run was interrupted during the copy (rollback step done, installed copy partial); the copy was finished by _Build/reports/finish_deploy.py and verified by sha256', 'game_folder_touched': False}
(D.HERE / 'reports' / 'deployment-0.1.9.json').write_text(json.dumps(rep, indent=1)); print(json.dumps(rep['files'], indent=1))
