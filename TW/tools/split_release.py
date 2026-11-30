"""The TW release files: build/release/ with the archive in numbered parts, the skudef and SHA256SUMS.

    python tools/split_release.py        after Rebuild_Tiberium_Noon.py and a passing tools/verify_merge.py

GitHub keeps every release asset under 2 GiB, and the TW archive is larger, so it ships as
Tiberium_Noon_TW.big.part001, .part002, ... (PART_BYTES each, the last one shorter), joined by plain concatenation in order:

    copy /b Tiberium_Noon_TW.big.part001 + Tiberium_Noon_TW.big.part002 Tiberium_Noon.big     (Windows)
    cat Tiberium_Noon_TW.big.part* > Tiberium_Noon.big                                         (shell)

SHA256SUMS lists the whole archive (under its release name), every part and the skudef. The tool proves the join: it streams
the parts back in order and requires the hash and size of build/Tiberium_Noon.big. Earlier release files in build/release/ are
replaced. Writes reports/release-<version>.json.
"""
import hashlib, json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import Rebuild_Tiberium_Noon as R  # noqa: E402

BUILD = HERE / 'build'
OUT = BUILD / 'release'
BIG, SKUDEF = 'Tiberium_Noon_TW.big', 'Tiberium_Noon_TW.skudef'
PART_BYTES = 2_000_000_000     # under GitHub's 2 GiB (2,147,483,648) per asset, with room to spare
CHUNK = 8 << 20


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(CHUNK), b''): h.update(b)
    return h.hexdigest()


def main():
    sums = {l.split()[1].lstrip('*'): l.split()[0] for l in (BUILD / 'SHA256SUMS').read_text().splitlines() if l.strip()}
    src = BUILD / 'Tiberium_Noon.big'
    whole = sha(src)
    assert whole == sums['Tiberium_Noon.big'], 'build/Tiberium_Noon.big does not match build/SHA256SUMS'
    assert sha(BUILD / 'Tiberium_Noon.skudef') == sums['Tiberium_Noon.skudef']
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    size, parts = src.stat().st_size, []
    with src.open('rb') as f:
        n = 0
        while True:
            left = PART_BYTES
            n += 1
            part = OUT / f'{BIG}.part{n:03d}'
            with part.open('wb') as o:
                while left:
                    b = f.read(min(left, CHUNK))
                    if not b: break
                    o.write(b); left -= len(b)
            if part.stat().st_size == 0:
                part.unlink(); break
            parts.append(part)
            if left: break
    assert all(p.stat().st_size < 2 ** 31 for p in parts)
    shutil.copy2(BUILD / 'Tiberium_Noon.skudef', OUT / SKUDEF)
    # The join: the parts in order must give back the archive, byte for byte.
    h, joined = hashlib.sha256(), 0
    for p in parts:
        with p.open('rb') as f:
            for b in iter(lambda: f.read(CHUNK), b''): h.update(b); joined += len(b)
    assert h.hexdigest() == whole and joined == size, 'joining the parts does not reproduce the archive'
    rows = [(whole, BIG)] + [(sha(p), p.name) for p in parts] + [(sha(OUT / SKUDEF), SKUDEF)]
    (OUT / 'SHA256SUMS').write_text(''.join(f'{d}  {n}\n' for d, n in rows), encoding='ascii', newline='\n')
    rep = {'version': R.VERSION, 'archive': BIG, 'sha256': whole, 'bytes': size, 'part_bytes': PART_BYTES,
           'parts': [{'name': p.name, 'bytes': p.stat().st_size, 'sha256': d} for (d, _), p in zip(rows[1:], parts)],
           'skudef': {'name': SKUDEF, 'bytes': (OUT / SKUDEF).stat().st_size, 'sha256': rows[-1][0]},
           'join_reproduces_archive': True, 'folder': str(OUT)}
    (HERE / 'reports' / f'release-{R.VERSION}.json').write_text(json.dumps(rep, indent=1) + '\n', encoding='utf-8', newline='\n')
    for d, n in rows: print(f'{d}  {n}')
    print(f'{len(parts)} parts join back to {BIG} ({size:,} bytes, sha256 {whole[:16]}...)')


if __name__ == '__main__':
    main()
