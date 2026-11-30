"""C-42 (KW 0.1.9): fix the skirmish crash (docs/CRASH_C42.md). Restores the research queues C-39 retyped.

    python tools/author_c42.py            (dry run: checks every anchor, writes nothing)
    python tools/author_c42.py --write    (applies the edits once; asserts the C-39 text first)

Root cause (read from cnc3ep1.dat 1.2, docs/CRASH_C42.md): the KW skirmish AI orders every unit into the factory's
*default* production queue, Object::getProductionUpdate(-1) (0x70126c), which is the lowest Type in the object's queue
map (AIPlayer vtable slot 0x64 -> 0x7aaf50: "if the default queue is empty, queue the unit in it"; the idle and cancel
checks 0x7f38e2 / 0x7f9ac6 read the same queue). C-39 gave the research queue of 15 source objects the untyped Type
INVALID (-1) so the command bar would find it; that made the research queue the default queue, so the AI built its
infantry, vehicles and aircraft inside the research queue of the Hand of Nod, the Secret Shrine and every deployed crawler.
No stock KW object has an INVALID queue next to a typed one; the UI build-queue registry (Sage::UICommon::BuildQueue,
0x9bd4be) never registers INVALID queues, and the owner's four crashes are all inside that registry (0x9bd625).

The fix puts Type="UPGRADE" back on exactly the queues C-39 changed (read from reports/c39-authoring.json), so every
object is again in a state stock KW knows: the default queue is a typed queue. The subfaction aliases regenerate from the
main objects on every build. The cost: the research clock on those buildings goes back to its 0.1.6 behaviour (the
research runs and finishes; the clock and grey-out do not show), recorded in docs/RESEARCH_OVERLAY.md and BACKLOG.md.

Writes reports/c42-authoring.json.
"""
from pathlib import Path
import sys, json, hashlib, re
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]
WRITE = '--write' in sys.argv
c39 = json.loads((F / 'reports/c39-authoring.json').read_text())
edits = {}; rows = []


def text(p):
    return edits[p][1] if p in edits else p.read_text(encoding='utf-8')


def span(s, oid):
    m = re.search(r'<GameObject id="%s"' % re.escape(oid), s); assert m, oid
    return m.start(), s.index('</GameObject>', m.start()) + len('</GameObject>')


def qtype(tag):
    m = re.search(r'\sType="([^"]*)"', tag); return m.group(1) if m else 'INVALID'


for r in c39['research_queues']:
    p = (F / r['file']).resolve(); oid, qid = r['object'], r['research_queue']
    s = text(p); a, b = span(s, oid); body = s[a:b]
    tags = re.findall(r'<ProductionUpdate\b[^>]*>', body)
    mine = [t for t in tags if re.search(r'\bid="%s"' % re.escape(qid), t)]
    assert len(mine) == 1, (oid, qid, len(mine))
    old = mine[0]
    assert qtype(old) == 'INVALID' and ' Type="INVALID"' in old, (oid, qid, 'already restored?')
    types_before = [qtype(t) for t in tags]
    assert types_before.count('INVALID') == 1 and 'UPGRADE' not in types_before, (oid, types_before)
    new = old.replace(' Type="INVALID"', ' Type="UPGRADE"'); assert body.count(old) == 1, oid
    nb = body.replace(old, new)
    types_after = [qtype(t) for t in re.findall(r'<ProductionUpdate\b[^>]*>', nb)]
    assert 'INVALID' not in types_after and types_after.count('UPGRADE') == 1, (oid, types_after)
    edits[p] = (edits[p][0] if p in edits else s, s[:a] + nb + s[b:])
    rank = {'MAIN_STRUCTURE': 0, 'OTHER_STRUCTURE': 1, 'INFANTRY': 2, 'VEHICLE': 3, 'AIRCRAFT': 4, 'UPGRADE': 5}
    rows.append({'object': oid, 'file': r['file'], 'research_queue': qid, 'type_before': 'INVALID', 'type_after': 'UPGRADE',
                 'queues_after': types_after, 'default_queue_after': min(types_after, key=rank.get),
                 'default_queue_before': 'INVALID (the research queue)'})

assert len(rows) == len(c39['research_queues']) == 15, len(rows)
sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files,', len(rows), 'research queues')
for r in rows: print('  %-48s %-34s INVALID -> UPGRADE; default queue now %s' % (r['object'], r['research_queue'], r['default_queue_after']))
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))
    (F / 'reports/c42-authoring.json').write_text(json.dumps({'tool': 'tools/author_c42.py', 'files': [
        {'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()],
        'research_queues': rows}, indent=1))
