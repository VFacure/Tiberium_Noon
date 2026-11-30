"""Explain every BIG-entry difference between two builds whose gameplay streams are payload-identical.

    python tools/explain_build_diff.py <old.big> <new.big> <report.json>

* cdata media: matched by type, instance and size fields of the name (the last field is a cache hash);
  the bytes must be equal.
* every stream (static_mod, static_l_mod, stringhashes, campaign map streams): assets compared by payload,
  imports and relocations; manifest differences must be confined to the asset source-path strings.
* anything else is listed as an unexplained difference.
"""
import sys, json, hashlib, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_builds import entries, blob
from stream_io import load


def stream_cmp(old, new, ro, rn, stem, tmp):
    out = {}
    for tag, big, rows in [('old', old, ro), ('new', new, rn)]:
        d = Path(tmp) / tag / stem.replace('/', '_'); d.mkdir(parents=True, exist_ok=True)
        for ext in ['manifest', 'bin', 'imp', 'relo']:
            if stem + '.' + ext in rows:
                (d / ('s.' + ext)).write_bytes(blob(big, rows[stem + '.' + ext]))
            else:
                (d / ('s.' + ext)).write_bytes(b'')
        h, assets = load(d / 's.manifest')
        out[tag] = ({a['name']: hashlib.sha256(a['bin'] + b'|' + a['imp'] + b'|' + a['relo']).hexdigest() for a in assets},
                    {a['name']: a.get('source', '') for a in assets}, h)
    po, so, ho = out['old']; pn, sn, hn = out['new']
    return {'assets': len(po), 'payload_differences': sorted(n for n in set(po) | set(pn) if po.get(n) != pn.get(n)),
            'source_path_differences': sum(1 for n in so if so[n] != sn.get(n)),
            'header_fields_differing': sorted(k for k in ho if ho[k] != hn.get(k) and k not in ('checksum',))}


def main():
    old, new, outp = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    ro, rn = entries(old), entries(new)
    key = lambda n: n.rsplit('.', 2)[0] if n.endswith('.cdata') else n
    cdo = {key(n): n for n in ro if n.endswith('.cdata')}; cdn = {key(n): n for n in rn if n.endswith('.cdata')}
    cdata_unequal = [k for k in cdo if k not in cdn or blob(old, ro[cdo[k]]) != blob(new, rn[cdn[k]])]
    stems = sorted({n.rsplit('.', 1)[0] for n in set(ro) | set(rn) if n.endswith('.manifest')})
    streams = {}
    with tempfile.TemporaryDirectory() as tmp:
        for s in stems:
            streams[s] = stream_cmp(old, new, ro, rn, s, tmp)
    other = [n for n in sorted(set(ro) | set(rn)) if not n.endswith(('.cdata', '.manifest', '.bin', '.imp', '.relo'))
             and (n not in ro or n not in rn or blob(old, ro[n]) != blob(new, rn[n]))]
    res = {'cdata_files': len(cdo), 'cdata_byte_differences': cdata_unequal,
           'streams': streams, 'stream_payload_differences': {s: v['payload_differences'] for s, v in streams.items() if v['payload_differences']},
           'other_entry_differences': other}
    outp.write_text(json.dumps(res, indent=1, default=str))
    print('cdata', len(cdo), 'byte differences', len(cdata_unequal))
    print('streams', len(streams), 'with payload differences:', {s: len(v) for s, v in res['stream_payload_differences'].items()})
    print('other entries differing:', other)


if __name__ == '__main__':
    main()
