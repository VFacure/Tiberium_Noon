#!/usr/bin/env python
"""STEP 3 (B-16): merge the reviewed description overrides into the TW string table.

    python merge_overrides.py <base mod.str> <out mod.str> [--tw-only]

Reads overrides/*.json, resolves labels shared by several objects (see RESOLUTION), and rewrites
only the Type:/Desc: labels the overrides name: existing labels change in place (every duplicate
block of that label), missing labels are appended in one block at the end. Every other byte of the
table stays identical; the tool asserts it.  Writes <out>.report.json and
../overrides/resolved-labels.json (the durable key -> text map, also used by the KW merge).
"""
import sys, os, re, json, glob, hashlib, collections
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); OV = os.path.join(HERE, '..', 'overrides')

# A label is one string; several objects may point at it. Where the curated texts of those objects differ,
# the label gets ONE text (object XML is not touched in a text-only step). key -> chosen (source object id | 'common-lines').
RESOLUTION = {
    'type:outpost': 'GDIMiniMCVOutpost',
    'type:crate': 'GDIMoneyCrate',
    'desc:playermoneycrate': 'GDIMoneyCrate',
    'type:techbuilding': 'CDMTower_Destroyed',
    'type:nodunmannedaircraft': 'NODParkedCarryall',
    'type:techbuildingmutanthovel': 'AlienCDMTower',
    'desc:tiberiumcrystal': 'common-lines',
    'type:nodlasercannon': 'NODLaserCannon',
    'type:nodrocketbunker': 'NODRocketBunker',
}
NBSP = ' '; BULLET = NBSP * 5 + '» '; NL = '\\n'


def load():
    by = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(OV, '*.json'))):
        if f.endswith('_stats.json') or f.endswith('resolved-labels.json'): continue
        d = json.load(open(f, encoding='utf-8'))
        for e in d['entries']:
            for kk, tt in (('type_key', 'type'), ('desc_key', 'desc')):
                k = e[kk]
                if not k: continue
                by.setdefault(k.lower(), {'label': k, 'cands': []})['cands'].append((e['primary'], len(e['ids']), e[tt], d['faction']))
    return by


def resolve(by):
    final = collections.OrderedDict(); conflicts = []
    for lk, v in by.items():
        texts = {c[2] for c in v['cands']}
        if len(texts) == 1:
            final[lk] = (v['label'], v['cands'][0][2]); continue
        how = RESOLUTION.get(lk); assert how, 'unresolved shared label ' + lk
        if how == 'common-lines':
            sets = [c[2].split(NL) for c in v['cands']]
            keep = [l for l in sets[0] if all(l in s for s in sets[1:])]
            # drop an ability bullet that differs; keep topics intact
            txt = NL.join(keep)
        else:
            m = [c for c in v['cands'] if c[0] == how]; assert m, (lk, how)
            txt = m[0][2]
        final[lk] = (v['label'], txt)
        conflicts.append(dict(label=v['label'], chosen=how, texts=[dict(object=c[0], objects=c[1], faction=c[3], text=c[2]) for c in v['cands']]))
    return final, conflicts


def main():
    base_path, out_path = sys.argv[1], sys.argv[2]
    raw = open(base_path, 'rb').read(); text = raw.decode('cp1252')
    by = load(); final, conflicts = resolve(by)
    blocks = list(re.finditer(r'(?ims)^([A-Za-z0-9_:.-]+)\r\n"(.*?)"\r\n(END)\r\n', text))
    changed = collections.OrderedDict(); same = []; seen = set(); pieces = []; pos = 0
    for m in blocks:
        lk = m[1].lower(); pieces.append(text[pos:m.start()]); pos = m.end()
        if lk in final:
            seen.add(lk); new = final[lk][1]
            if m[2] == new: same.append(m[1]); pieces.append(m[0])
            else:
                changed.setdefault(m[1], 0); changed[m[1]] += 1
                pieces.append(f'{m[1]}\r\n"{new}"\r\n{m[3]}\r\n')
        else: pieces.append(m[0])
    pieces.append(text[pos:])
    body = ''.join(pieces)
    added = [(final[lk][0], final[lk][1]) for lk in final if lk not in seen]
    tail = ''
    if added:
        tail = '// Description overhaul (M-15 / B-16): labels that did not exist in this table\r\n\r\n' + ''.join(f'{k}\r\n"{t}"\r\nEND\r\n\r\n' for k, t in added)
    out = body + tail
    for t in (v[1] for v in final.values()):
        assert '\r' not in t and '\n' not in t and '"' not in t, 'raw break or quote in text'
    data = out.encode('cp1252')                          # raises if a glyph is not cp1252
    open(out_path, 'wb').write(data)
    # ---- self-check: every label not named by the overrides is byte-identical
    def blockmap(t):
        d = collections.OrderedDict()
        for m in re.finditer(r'(?ims)^([A-Za-z0-9_:.-]+)\r\n"(.*?)"\r\n(END)\r\n', t): d.setdefault(m[1].lower(), []).append(m[2])
        return d
    a, b = blockmap(text), blockmap(out)
    other_changed = [k for k in a if k not in final and a[k] != b.get(k)]
    other_lost = [k for k in a if k not in b]
    new_other = [k for k in b if k not in a and k not in final]
    assert not other_changed and not other_lost and not new_other, (other_changed[:5], other_lost[:5], new_other[:5])
    for lk, (label, t) in final.items(): assert all(x == t for x in b[lk]), lk
    rep = dict(base=base_path, base_sha256=hashlib.sha256(raw).hexdigest(), out=out_path, out_sha256=hashlib.sha256(data).hexdigest(),
               labels_in_overrides=len(final), changed_existing=len(changed), changed_blocks=sum(changed.values()), already_identical=len(same),
               added_new=len(added), other_labels_changed=0, base_labels=len(a), out_labels=len(b),
               added_labels=[k for k, _ in added], changed_labels=list(changed), shared_label_conflicts=conflicts,
               skipped_empty_keys='objects whose Description attribute is empty have no label to fill (see STEP3_REPORT.md)')
    json.dump(rep, open(out_path + '.report.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({v[0]: v[1] for v in final.values()}, open(os.path.join(OV, 'resolved-labels.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print({k: v for k, v in rep.items() if not isinstance(v, (list, dict))})


if __name__ == '__main__':
    main()
