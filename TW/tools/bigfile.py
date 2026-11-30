"""Read and write C&C3 BIG4 archives. Standard library only.

A BIG4 archive is: b'BIG4', the total file size (little-endian u32), the entry count and the offset of the first
data byte (both big-endian u32), then one record per entry (offset and size, big-endian u32, then the NUL-terminated
path), then the data. The game looks files up by path, case- and separator-insensitively.
"""
import hashlib
import struct
from pathlib import Path

CHUNK = 8 << 20


def norm(name):
    """The lookup key the game uses for a path: lower case, forward slashes."""
    return name.replace(chr(92), '/').lower()


def catalog(path):
    """Entries in archive order: dicts with name (as stored), offset and size."""
    path = Path(path)
    with path.open('rb') as f:
        if f.read(4) != b'BIG4':
            raise ValueError(f'{path}: not a BIG4 archive')
        total = struct.unpack('<I', f.read(4))[0]
        count, start = struct.unpack('>II', f.read(8))
        if total != path.stat().st_size:
            raise ValueError(f'{path}: header size {total} != file size {path.stat().st_size}')
        out = []
        for _ in range(count):
            off, size = struct.unpack('>II', f.read(8))
            name = bytearray()
            while (c := f.read(1)) != b'\0':
                if not c:
                    raise ValueError(f'{path}: truncated entry table')
                name.extend(c)
            out.append({'name': name.decode('ascii'), 'offset': off, 'size': size})
    for e in out:
        if e['offset'] < start or e['offset'] + e['size'] > total:
            raise ValueError(f"{path}: entry {e['name']} lies outside the data area")
    return out


def read_entry(f, entry):
    f.seek(entry['offset'])
    return f.read(entry['size'])


def entry_sha256(f, entry):
    f.seek(entry['offset'])
    h, left = hashlib.sha256(), entry['size']
    while left:
        block = f.read(min(left, CHUNK))
        if not block:
            raise IOError(f"short read in {entry['name']}")
        h.update(block)
        left -= len(block)
    return h.hexdigest()


def file_sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(CHUNK), b''):
            h.update(block)
    return h.hexdigest()


def write(dest, plan):
    """Write a BIG4 archive. plan: list of (name, source) where source is bytes or (path, offset, size).

    Entries are written in plan order, data packed without gaps. Returns the entry records written.
    """
    names = [n.encode('ascii') for n, _ in plan]
    start = 16 + sum(9 + len(n) for n in names)
    sizes = [len(s) if isinstance(s, (bytes, bytearray)) else s[2] for _, s in plan]
    total = start + sum(sizes)
    if total >= 2 ** 32:
        raise ValueError(f'archive would be {total} bytes; BIG4 offsets are 32-bit')
    records, off = [], start
    for (n, _), size in zip(plan, sizes):
        records.append({'name': n, 'offset': off, 'size': size})
        off += size
    dest = Path(dest)
    tmp = dest.with_suffix(dest.suffix + '.partial')
    handles = {}
    try:
        with tmp.open('wb') as out:
            out.write(b'BIG4' + struct.pack('<I', total) + struct.pack('>II', len(plan), start))
            for r, n in zip(records, names):
                out.write(struct.pack('>II', r['offset'], r['size']) + n + b'\0')
            assert out.tell() == start
            for (_, src), size in zip(plan, sizes):
                if isinstance(src, (bytes, bytearray)):
                    out.write(src)
                    continue
                p, o, _ = src
                f = handles.get(p) or handles.setdefault(p, Path(p).open('rb'))
                f.seek(o)
                left = size
                while left:
                    block = f.read(min(left, CHUNK))
                    if not block:
                        raise IOError(f'short read from {p}')
                    out.write(block)
                    left -= len(block)
            assert out.tell() == total
    finally:
        for f in handles.values():
            f.close()
    tmp.replace(dest)
    return records
