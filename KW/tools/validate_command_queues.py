"""Compare every finalized command queue with the actual compiled KW tables."""
from pathlib import Path
import sys,json,struct
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build'
from stream_io import load_selected
from manifest import read_manifest
gold=json.loads((B/'inputs/tw-commandsets.json').read_text());names={}
crane_report=F/'reports/crane-defenses-034.json'
crane_overrides={r['asset'].split(':',1)[1]:r for r in json.loads(crane_report.read_text())['menus']} if crane_report.exists() else {}
queue_report=F/'reports/command-queue-overrides-057.json'
queue_overrides={r['queue']:r for r in json.loads(queue_report.read_text())['overrides']} if queue_report.exists() else {}
c36_report=F/'reports/command-queue-overrides-c36.json'  # C-36: crawler queues, chained after 057
c36_overrides={r['queue']:r for r in json.loads(c36_report.read_text())['overrides']} if c36_report.exists() else {}
c37_report=F/'reports/command-queue-overrides-c37.json'  # C-37: Air Supremacy research removed, Lancer Jump Jets; chained after C-36
c37_overrides={r['queue']:r for r in json.loads(c37_report.read_text())['overrides']} if c37_report.exists() else {}
c38_report=F/'reports/command-queue-overrides-c38.json'  # C-38: clickable Jump Jet button on the Zone Lancer; chained after C-37
c38_overrides={r['queue']:r for r in json.loads(c38_report.read_text())['overrides']} if c38_report.exists() else {}
c43_report=F/'reports/command-queue-overrides-c43.json'  # C-43: tweak lists and queue-order review; chained after C-38
c43_overrides={r['queue']:r for r in json.loads(c43_report.read_text())['overrides']} if c43_report.exists() else {}
extra_overrides=[]  # C-45 (spell buttons) and C-46 (themed uplinks), chained after C-43 in this order
for tag in ('c45','c46'):
    rp=F/('reports/command-queue-overrides-%s.json'%tag)
    extra_overrides.append((tag,{r['queue']:r for r in json.loads(rp.read_text())['overrides']} if rp.exists() else {}))
for p in [*sorted((B/'reference/KW').glob('*.manifest')),B/'candidate/data/static_mod.manifest']:
    for a in read_manifest(p)[1]:names[(int(a['type_id'],16),int(a['instance_id'],16))]=a['name']
_,aa=load_selected(B/'candidate/data/static_mod.manifest',lambda a:a['name'].startswith('LogicCommandSet:'))
aa={a['name'].split(':',1)[1]:a for a in aa};rows=[];errors=[]
for name,want in gold.items():
    if name in crane_overrides:
        approved=crane_overrides[name]
        assert approved['before_commands']==gold[name],('Unrecognized crane baseline',name)
        assert set(approved['before_commands'])<=set(approved['after_commands'])
        assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
        want=approved['after_commands']
    if name in queue_overrides:
        approved=queue_overrides[name]
        assert approved['before_commands']==want,('Unrecognized queue baseline',name)
        assert set(approved['before_commands'])-set(approved['after_commands'])==set(approved['removed_commands'])
        assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
        want=approved['after_commands']
    if name in c36_overrides:
        approved=c36_overrides[name]
        assert approved['before_commands']==want,('Unrecognized C-36 queue baseline',name)
        assert set(approved['before_commands'])-set(approved['after_commands'])==set(approved['removed_commands'])
        assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
        want=approved['after_commands']
    if name in c37_overrides:
        approved=c37_overrides[name]
        assert approved['before_commands']==want,('Unrecognized C-37 queue baseline',name)
        assert set(approved['before_commands'])-set(approved['after_commands'])==set(approved['removed_commands'])
        assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
        want=approved['after_commands']
    if name in c38_overrides:
        approved=c38_overrides[name]
        assert approved['before_commands']==want,('Unrecognized C-38 queue baseline',name)
        assert set(approved['before_commands'])-set(approved['after_commands'])==set(approved['removed_commands'])
        assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
        want=approved['after_commands']
    if name in c43_overrides:
        approved=c43_overrides[name]
        assert approved['before_commands']==want,('Unrecognized C-43 queue baseline',name)
        assert set(approved['before_commands'])-set(approved['after_commands'])==set(approved['removed_commands'])
        assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
        want=approved['after_commands']
    for tag,ov in extra_overrides:
        if name in ov:
            approved=ov[name]
            assert approved['before_commands']==want,('Unrecognized %s queue baseline'%tag.upper(),name)
            assert set(approved['before_commands'])-set(approved['after_commands'])==set(approved['removed_commands'])
            assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
            want=approved['after_commands']
    if name not in aa:errors.append({'queue':name,'error':'absent compiled queue'});continue
    a=aa[name];n,p=struct.unpack_from('<II',a['bin'],4);actual=[]
    for i in range(n):
        idx=struct.unpack_from('<I',a['bin'],p+4*i)[0];actual.append(names[tuple(a['references'][idx])].split(':',1)[1])
    if [s.lower() for s in actual]!=[s.lower() for s in want]:errors.append({'queue':name,'expected':want,'actual':actual})
    rows.append({'queue':name,'commands':len(actual),'order_matches':actual==want})
report={'queues_checked':len(rows),'errors':errors,'passed':not errors,'queues':rows,'approved_crane_defense_overrides':sorted(crane_overrides),'approved_queue_overrides_057':sorted(queue_overrides),'approved_queue_overrides_c36':sorted(c36_overrides),'approved_queue_overrides_c37':sorted(c37_overrides),'approved_queue_overrides_c38':sorted(c38_overrides),'approved_queue_overrides_c43':sorted(c43_overrides),'approved_queue_overrides_c45_c46':sorted({q for _,o in extra_overrides for q in o}),'scope':'All frozen final Firestorm commandsets, with explicitly audited crane defense restoration; ordinary/crawler/ability queues otherwise unchanged.'}
(B/'reports/command-queue-parity-validation.json').write_text(json.dumps(report,indent=2));print('Actual compiled queue parity:',len(rows),'queues;',len(errors),'differences');assert not errors,errors[:5]
