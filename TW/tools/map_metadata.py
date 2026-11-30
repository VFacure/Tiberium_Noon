"""B-17: the skirmish map list of Tiberium Noon (TW). Standard library only.

The base archive (Firestorm 1.12) ships its own `data/mapmetadata.*` stream. It has the same file name as the stock
stream of the game (`MP/1.9/patch9.big`), so the game reads Firestorm's copy and never sees the stock one. Firestorm's
copy holds the asset `MapMetaData:TheMapCache` (its own maps, the campaign maps, display names written out with an
`[FS] ` prefix) and none of the stock skirmish maps: they vanished from the list although their map files are still in
the game folder. This module rewrites that stream, in place, in two steps:

1. every display name `[FS] <name>` becomes `<name>` (the freed five bytes are NULs, so no pointer in the asset moves).
   No suffix: a Firestorm map that revamps a stock map keeps the plain name (B-18);
2. the stock asset `MapMetaData:Multiplayer` (the 25 stock skirmish maps, game patch 1.9) is appended to the stream
   as one more asset, without the maps Firestorm revamped (STOCK_REVAMPED, docs/MAPS.md): their records are cut out
   of the record array (the array shrinks, the freed bytes stay zero, the string pool does not move). Its bytes are read from the owner's game folder (`TN_TW_GAME`, default below), checked against
   the pinned hashes, and not stored in this repository.

Used by Rebuild_Tiberium_Noon.py.  `python tools/map_metadata.py` runs the self test against the built archive.
"""
import hashlib
import os
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bigfile  # noqa: E402

GAME = Path(os.environ.get('TN_TW_GAME', r'D:/SteamLibrary/steamapps/common/Command and Conquer 3 Tiberium Wars'))
STOCK_BIG = 'MP/1.9/patch9.big'
STOCK_STREAM = 'data/mapmetadata'
PARTS = ('manifest', 'bin', 'imp', 'relo')
FS_ASSET = 'MapMetaData:TheMapCache'
STOCK_ASSET = 'MapMetaData:Multiplayer'

# SHA-256 of the four stock entries as stored in MP/1.9/patch9.big (compressed as shipped).
STOCK_SHA = {
    'manifest': '5fd713b0cbc5e01f221b6e6c30d0221cfbe580cb2123852c47d284ee5d93041d',
    'bin': 'e20c6f84700b51066fde17734c13a9256e3b69ff087827a7cb6af34c62f9cbfa',
    'imp': '971802e2fdd9beb50a286a61acdb58977efe7a8c8dcf53ee10c46eb155a7d7fb',
    'relo': '1f1eaaffa0d4c2251727bb6fbddda0904c59cf5e12e0c98d040c079063de45d6',
}

# Stock skirmish maps that Firestorm revamped (B-18; pairing and evidence in docs/MAPS.md): not restored to the list.
STOCK_REVAMPED = {
    'MAP_MP_2_BASS1': 'FS_Tournament_Dustbowl', 'MAP_MP_2_BLACK2': 'FS_Tournament_Arena', 'MAP_MP_2_BLACK5': 'FS_Smashed_Town_USA',
    'MAP_MP_2_BLACK7': 'FS_Tournament_Tower', 'MAP_MP_2_BLACK9': 'FS_Pipeline_Nightmares', 'MAP_MP_2_CHUCK1': 'FS_Tournament_Coastline',
    'MAP_MP_2_WILL1': 'FS_Infested_Rift', 'MAP_MP_3_BLACK1': 'FS_Unfair_Advantage', 'MAP_MP_4_BENDER': 'FS_Unfriendly_Skies',
    'MAP_MP_4_BLACK6': 'FS_Backwater_Brawl', 'MAP_MP_4_CHUCK1': 'FS_Jaded_Serenity', 'MAP_MP_4_RAO': 'FS_Redzone_Rampage',
    'MAP_MP_8_BASS': 'FS_The_Rocktagon',
}
STOCK_REC = 60  # bytes per record of the stock asset: [hash, len, ptr, len, ptr(id), players, hash2, len, ptr(path), w, h, border, nstarts, ptr(starts), flags]
FS_NAME = re.compile(rb'\[FS\] ([^\0]*)\0')


# --- RefPack (the stock patch archives store streams compressed) ---------------------------------------------------
def unpack(b):
    if len(b) < 5 or b[1] != 251 or b[0] not in (16, 144):
        return bytes(b)
    n = 4 if b[0] & 128 else 3
    size = int.from_bytes(b[2:2 + n], 'big')
    p = 2 + n
    out = bytearray()
    while True:
        c = b[p]; p += 1
        run = off = 0
        if c < 128:
            d = b[p]; p += 1; lit = c & 3; run = ((c & 28) >> 2) + 3; off = ((c & 96) << 3) + d + 1
        elif c < 192:
            d, e = b[p:p + 2]; p += 2; lit = d >> 6; run = (c & 63) + 4; off = ((d & 63) << 8) + e + 1
        elif c < 224:
            d, e, f = b[p:p + 3]; p += 3; lit = c & 3; run = ((c & 12) << 6) + f + 5; off = ((c & 16) << 12) + (d << 8) + e + 1
        elif c < 252:
            lit = ((c & 31) << 2) + 4
        else:
            lit = c & 3
        out.extend(b[p:p + lit]); p += lit
        if run:
            pat = out[-off:]
            out.extend((pat * ((run + off - 1) // off))[:run])
        if c >= 252:
            break
    if len(out) != size:
        raise ValueError(f'refpack: {len(out)} bytes, header says {size}')
    return bytes(out)


# --- SAGE stream manifest -------------------------------------------------------------------------------------------
HEAD = struct.Struct('<BBH11I')
ENT = struct.Struct('<11I')


class Manifest:
    def __init__(self, raw):
        (self.zero, self.linked, self.version, self.checksum, self.types_hash, count, self.total, self.max_bin, self.max_relo,
         self.max_imp, refs_n, sref_n, names_n, src_n) = HEAD.unpack_from(raw, 0)
        p = HEAD.size
        self.entries = [list(ENT.unpack_from(raw, p + i * ENT.size)) for i in range(count)]
        p += count * ENT.size
        self.refs = raw[p:p + refs_n]; p += refs_n
        self.sref = raw[p:p + sref_n]; p += sref_n
        self.names = raw[p:p + names_n]; p += names_n
        self.sources = raw[p:p + src_n]; p += src_n
        if p != len(raw):
            raise ValueError('manifest has trailing bytes')

    def cstr(self, blob, off):
        return blob[off:blob.index(b'\0', off)].decode('ascii')

    def name(self, e):
        return self.cstr(self.names, e[6])

    def source(self, e):
        return self.cstr(self.sources, e[7])

    def offsets(self):
        """Per entry: (bin, relo, imp) byte offsets inside the data area (after each file's 4 byte checksum)."""
        b = r = i = 0
        out = []
        for e in self.entries:
            out.append((b, r, i)); b += e[8]; r += e[9]; i += e[10]
        return out

    def pack(self):
        self.total = sum(e[8] for e in self.entries)
        self.max_bin = max(self.max_bin, max(e[8] for e in self.entries))
        self.max_relo = max(self.max_relo, max(e[9] for e in self.entries))
        self.max_imp = max(self.max_imp, max(e[10] for e in self.entries))
        head = HEAD.pack(self.zero, self.linked, self.version, self.checksum, self.types_hash, len(self.entries), self.total,
                         self.max_bin, self.max_relo, self.max_imp, len(self.refs), len(self.sref), len(self.names), len(self.sources))
        return head + b''.join(ENT.pack(*e) for e in self.entries) + self.refs + self.sref + self.names + self.sources


def stock_parts():
    """The four files of the stock stream, decompressed, with the checksum prefix removed from bin/imp/relo."""
    big = GAME / STOCK_BIG
    if not big.is_file():
        raise SystemExit(f'stock game archive missing: {big} (set TN_TW_GAME)')
    cat = {bigfile.norm(e['name']): e for e in bigfile.catalog(big)}
    raw = {}
    with big.open('rb') as f:
        for part in PARTS:
            raw[part] = bigfile.read_entry(f, cat[f'{STOCK_STREAM}.{part}'])
    for part, want in STOCK_SHA.items():
        got = hashlib.sha256(raw[part]).hexdigest()
        if want is not None and got != want:
            raise SystemExit(f'{STOCK_BIG} {STOCK_STREAM}.{part}: sha256 {got} != pinned {want}')
    man = unpack(raw['manifest'])
    data = {p: unpack(raw[p]) for p in ('bin', 'imp', 'relo')}
    m = Manifest(man)
    return m, {p: d[4:] for p, d in data.items()}, {p: hashlib.sha256(raw[p]).hexdigest() for p in PARTS}


def drop_stock_maps(sbin, srelo, so, se):
    """Cut the STOCK_REVAMPED records out of the stock asset. The records are a fixed-size array at offset 12 (count at 4,
    array pointer at 8); the kept ones move down, the freed tail stays zero, the string pool and its pointers do not move.
    Returns the new bin and relo (each still carrying its 4 byte checksum slot removed, like the input) and the dropped ids."""
    abin = bytearray(sbin[so[0]:so[0] + se[8]])
    arelo = srelo[so[1]:so[1] + se[9]]
    sites = list(struct.unpack('<%dI' % (len(arelo) // 4), arelo))
    count, base = struct.unpack_from('<2I', abin, 4)
    assert base == 12
    ids = []
    for i in range(count):
        o = base + i * STOCK_REC
        ptr = struct.unpack_from('<I', abin, o + 16)[0]
        ids.append(abin[ptr:abin.index(b'\0', ptr)].decode())
    unknown = sorted(set(STOCK_REVAMPED) - {i.upper() for i in ids})
    if unknown:
        raise SystemExit(f'STOCK_REVAMPED names maps the stock asset does not have: {unknown}')
    keep = [i for i, n in enumerate(ids) if n.upper() not in STOCK_REVAMPED]
    end = base + count * STOCK_REC
    records = [bytes(abin[base + i * STOCK_REC:base + (i + 1) * STOCK_REC]) for i in keep]
    abin[base:end] = b''.join(records) + bytes(end - base - len(records) * STOCK_REC)
    struct.pack_into('<I', abin, 4, len(keep))
    new_sites = []
    for s in sites:
        if base <= s < end:
            r, k = divmod(s - base, STOCK_REC)
            if r not in keep:
                continue
            s = base + keep.index(r) * STOCK_REC + k
        new_sites.append(s)
    new_sites.sort()
    arelo = struct.pack('<%dI' % len(new_sites), *new_sites)
    return bytes(abin), arelo, [ids[i] for i in range(count) if i not in keep]


def patch(files):
    """files: {'manifest','bin','imp','relo': bytes} of Firestorm's stream. Returns the rewritten four and a report."""
    m = Manifest(files['manifest'])
    names = [m.name(e) for e in m.entries]
    if names.count(FS_ASSET) != 1 or STOCK_ASSET in names:
        raise SystemExit('unexpected assets in the base map metadata stream')
    idx = names.index(FS_ASSET)
    off = m.offsets()[idx][0] + 4
    end = off + m.entries[idx][8]
    binary = bytearray(files['bin'])
    hits = list(FS_NAME.finditer(binary))
    if not hits or any(not (off <= h.start() and h.end() <= end) for h in hits) or binary.count(b'[FS]') != len(hits):
        raise SystemExit('[FS] prefixes outside the TheMapCache asset or in another shape than "[FS] name"')
    renamed = []
    for h in hits:
        name = h.group(1)
        new = name + b'\0' * 6
        assert len(new) == h.end() - h.start()
        binary[h.start():h.end()] = new
        renamed.append(name.decode())
    # append the stock asset, without the maps Firestorm revamped
    sm, sdata, shas = stock_parts()
    sidx = [i for i, e in enumerate(sm.entries) if sm.name(e) == STOCK_ASSET]
    if len(sidx) != 1:
        raise SystemExit(f'stock stream has no single {STOCK_ASSET}')
    se = sm.entries[sidx[0]]
    so = sm.offsets()[sidx[0]]
    if sm.refs[se[4]:se[4] + 8 * se[5]]:
        raise SystemExit('the stock asset has references: not supported')
    if [e for e in m.entries if e[0] == se[0] and e[1] == se[1]]:
        raise SystemExit('asset id clash')
    add_bin, add_relo, dropped = drop_stock_maps(sdata['bin'], sdata['relo'], so, se)
    add_imp = sdata['imp'][so[2]:so[2] + se[10]]
    entry = [se[0], se[1], se[2], se[3], len(m.refs), 0, len(m.names), len(m.sources), len(add_bin), len(add_relo), len(add_imp)]
    m.names += (STOCK_ASSET + '\0').encode(); m.sources += (sm.source(se) + '\0').encode()
    m.entries.append(entry)
    out = {'manifest': m.pack(), 'bin': bytes(binary) + add_bin, 'relo': files['relo'] + add_relo, 'imp': files['imp'] + add_imp}
    report = {'renamed': renamed, 'stock_asset': STOCK_ASSET, 'stock_asset_bytes': len(add_bin),
              'stock_maps_dropped_as_revamped': dropped, 'stock_entry_sha256': shas}
    return out, report


def read_names(files):
    """Every `Map:<id>/Desc` display name in the stream: [(map id, display name)] in file order."""
    b = files['bin']
    out = []
    for m in re.finditer(rb'Map:([A-Za-z0-9_]+)/Desc\0+([^\0]*)\0+Data\\maps', b):
        out.append((m.group(1).decode(), m.group(2).decode('latin1')))
    return out


if __name__ == '__main__':
    sys.exit('use Rebuild_Tiberium_Noon.py and tools/validate_maps.py')
