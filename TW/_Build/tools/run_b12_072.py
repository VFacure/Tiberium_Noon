"""B-12: run the whole authoring (see author_b12_072.py). Starts from a clean _Build/source (asserted)."""
import json, sys
from author_b12_072 import *
import author_b12_072 as A
from author_b12_queues import *
import author_b12_queues as Qs
from author_b12_misc import *
import author_b12_misc as M
from inventory import B
import b12_lib as L


def clean_tree():
    r = L.git('status', '--porcelain', '--', 'TW/_Build/source')
    assert r.returncode == 0 and not r.stdout.strip(), ('_Build/source is not clean:\n' + r.stdout[:600])


def main(extra=()):
    clean_tree()
    d = zone_weapons()
    numbers()
    rows = crawler_ranges()
    gating()
    queues()
    n = write_queues()
    aerial_mantis()
    scrin_funds()
    mission_names()
    produces_texts()
    for fn in extra:
        fn()
    out = {'removed': REMOVED, 'text_edits': TEXT_EDITS, 'text_delete': TEXT_DELETE, 'queue_sets_changed': n,
           'queues_before': BEFORE, 'queues_after': {cs: Qs.Q[cs] for cs in Qs.Q}, 'doc': DOC,
           'new_assets': sorted(k for k in NEWCMDS)}
    (B / 'reports').mkdir(exist_ok=True)
    (B / 'reports/author-b12-072.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    (B / 'reports/author-b12-072.txt').write_text('\n'.join(L.LOG) + '\n', encoding='utf-8')
    print(len(L.LOG), 'source edits;', n, 'queue sets rewritten;', len(TEXT_EDITS), 'text edits;', len(REMOVED), 'assets removed')


if __name__ == '__main__':
    main()
