"""Read the stock English strings of Tiberium Wars 1.9 (cnc3.csf in Lang-english/1.9/patch9.big), read-only.

    python stock_strings.py <out.json>  [game folder]

Writes {label (lower case): text} with line breaks as the two characters backslash and n, the way data/mod.str stores them.
The audit and build_b08_068.py use it for units whose description the mod does not override yet.
"""
import json, struct, sys
from pathlib import Path

GAME = Path(sys.argv[2] if len(sys.argv) > 2 else r'D:\SteamLibrary\steamapps\common\Command and Conquer 3 Tiberium Wars')


def big_entry(big, name):
    with open(big, 'rb') as f:
        head = f.read(16)
        assert head[:4] in (b'BIG4', b'BIGF'), big
        n, _ = struct.unpack('>II', head[8:16])
        for _ in range(n):
            off, size = struct.unpack('>II', f.read(8))
            nm = b''
            while True:
                c = f.read(1)
                if c == b'\0':
                    break
                nm += c
            if nm.decode('latin1').replace(chr(92), '/').lower() == name:
                f.seek(off)
                return f.read(size)
    raise KeyError(name)


def unrefpack(d):
    """EA RefPack (10 FB header), as the patch archives store some files."""
    assert d[0] == 0x10 and d[1] == 0xfb
    size = (d[2] << 16) | (d[3] << 8) | d[4]
    i, out = 5, bytearray()
    while i < len(d):
        b0 = d[i]
        if b0 < 0x80:
            b1 = d[i + 1]; i += 2; lit = b0 & 3; cnt = ((b0 & 0x1c) >> 2) + 3; off = ((b0 & 0x60) << 3) + b1 + 1
        elif b0 < 0xc0:
            b1, b2 = d[i + 1], d[i + 2]; i += 3; lit = (b1 >> 6) & 3; cnt = (b0 & 0x3f) + 4; off = ((b1 & 0x3f) << 8) + b2 + 1
        elif b0 < 0xe0:
            b1, b2, b3 = d[i + 1], d[i + 2], d[i + 3]; i += 4; lit = b0 & 3; cnt = ((b0 & 0x0c) << 6) + b3 + 5; off = ((b0 & 0x10) << 12) + (b1 << 8) + b2 + 1
        elif b0 < 0xfc:
            i += 1; lit = ((b0 & 0x1f) + 1) * 4; out += d[i:i + lit]; i += lit; continue
        else:
            i += 1; lit = b0 & 3; out += d[i:i + lit]; break
        out += d[i:i + lit]; i += lit
        s = len(out) - off
        for k in range(cnt):
            out.append(out[s + k])
    assert len(out) == size, (len(out), size)
    return bytes(out)


def parse_csf(d):
    if d[:2] == b'\x10\xfb':
        d = unrefpack(d)
    assert d[:4] == b' FSC', 'not a CSF file'
    _, nlabels, _, _, _ = struct.unpack('<IIIII', d[4:24])
    i, out = 24, {}
    for _ in range(nlabels):
        assert d[i:i + 4] == b' LBL', i
        count, ln = struct.unpack('<II', d[i + 4:i + 12]); i += 12
        label = d[i:i + ln].decode('latin1'); i += ln
        text = ''
        for k in range(count):
            tag = d[i:i + 4]; n = struct.unpack('<I', d[i + 4:i + 8])[0]; i += 8
            raw = bytes((~b) & 0xff for b in d[i:i + 2 * n]); i += 2 * n
            if k == 0:
                text = raw.decode('utf-16-le')
            if tag == b'WRTS':
                m = struct.unpack('<I', d[i:i + 4])[0]; i += 4 + m
        out[label.lower()] = text.replace('\r\n', '\n').replace('\n', '\\n')
    return out


def load(game=GAME):
    return parse_csf(big_entry(Path(game) / 'Lang-english/1.9/patch9.big', 'cnc3.csf'))


if __name__ == '__main__':
    s = load()
    Path(sys.argv[1]).write_text(json.dumps(s, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(s), 'stock strings')
