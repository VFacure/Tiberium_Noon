"""C-43: every unit queue of the built stream follows one master order per faction and tab (docs/QUEUE_ORDER.md).

    python tools/validate_queue_order.py [static_mod.manifest]     (default: the current candidate)

Fails when, in any command set and any unit tab (INFANTRY, VEHICLE, AIRCRAFT):
  * a non-vanilla unit comes before a vanilla one (vanilla = built by a stock KW 1.2 factory, tools/c43_queues.py);
  * two units of one faction appear in an order different from the master order (so A before B in one queue and B
    before A in another is impossible);
  * a unit appears twice.
The master order is rebuilt from the stream itself, so a later change that breaks the rule cannot hide in a stale list.
Writes _Build/reports/queue-order-validation.json.
"""
from pathlib import Path
import sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import c43_queues as Q

man = Path(sys.argv[1]) if len(sys.argv) > 1 else Q.B / 'candidate/data/static_mod.manifest'
sets, cmds = Q.stream_tables(man)
master = Q.master_order(sets, cmds)
bad = Q.check(sets, cmds, master)
checked = sum(1 for s in sets if s not in Q.SKIP and Q.build_entries(sets[s], cmds))
report = {'manifest': str(man), 'queues_checked': checked, 'violations': [{'queue': a, 'tab': b, 'problem': c} for a, b, c in bad],
          'passed': not bad, 'master': {'%s/%s' % k: v for k, v in sorted(master.items())},
          'vanilla_rule': 'built by a stock KW 1.2 factory (inputs/kw-stock-commandsets), or its Firestorm rebuild (c43_queues.EQUIV)'}
(Q.B / 'reports/queue-order-validation.json').write_text(json.dumps(report, indent=1))
print('Queue order:', checked, 'queues,', len(bad), 'violations')
for v in bad[:20]: print('  ', v)
assert not bad
