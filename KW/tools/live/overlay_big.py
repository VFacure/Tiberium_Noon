"""Write a small BIG4 archive from loose files, for live diagnostics layered over a build.

    python tools/live/overlay_big.py <out.big> <archive-path>=<file> [...]
"""
import struct, sys
from pathlib import Path

out = Path(sys.argv[1]); items = [a.split('=', 1) for a in sys.argv[2:]]
data = [(n.replace('/', chr(92)).encode('ascii'), Path(p).read_bytes()) for n, p in items]
start = 16 + sum(8 + len(n) + 1 for n, _ in data)
size = start + sum(len(b) for _, b in data)
with out.open('wb') as f:
    f.write(b'BIG4' + struct.pack('<I', size) + struct.pack('>II', len(data), start))
    off = start
    for n, b in data:
        f.write(struct.pack('>II', off, len(b)) + n + b'\0'); off += len(b)
    for _, b in data: f.write(b)
print('wrote', out, size)
