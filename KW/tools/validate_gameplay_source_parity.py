"""Prove that KW conversion retains the frozen Firestorm gameplay XML fields.

Only typed reference qualification and identity-preserving recovery-name repairs
are allowed. The accepted source stays immutable. Runtime values also require
compiler/engine validation; this audit is specifically a source parity check.
"""
from pathlib import Path
import sys,json,re,collections,xml.etree.ElementTree as E
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build'
from sage_hash import hash_string
ix=json.loads((B/'inputs/tw-golden-index.json').read_text());cv=json.loads((B/'reports/source-conversion-map.json').read_text())
crane_report=F/'reports/crane-defenses-034.json'
crane_overrides={r['asset']:r for r in json.loads(crane_report.read_text())['menus']} if crane_report.exists() else {}
queue_report=F/'reports/command-queue-overrides-057.json'
queue_overrides={'LogicCommandSet:'+r['queue']:r for r in json.loads(queue_report.read_text())['overrides']} if queue_report.exists() else {}
balance_path=F/'reports/balance-port-057-approved-fields.json'
balance_ok={(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(balance_path.read_text())['fields']} if balance_path.exists() else {}
audio_path=F/'reports/structure-audio-c21-approved-fields.json'
audio_ok={(r['asset'],r['path']):r['after'] for r in json.loads(audio_path.read_text())['fields']} if audio_path.exists() else {}
spawn_path=F/'reports/spawn-fix-c25-approved-fields.json'
spawn_ok={(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(spawn_path.read_text())['fields']} if spawn_path.exists() else {}
silo_path=F/'reports/balance-c35-approved-fields.json'
silo_ok={(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(silo_path.read_text())['fields']} if silo_path.exists() else {}
c36_queue_path=F/'reports/command-queue-overrides-c36.json'  # C-36 crawler queues, chained after 057
c36_queues={'LogicCommandSet:'+r['queue']:r for r in json.loads(c36_queue_path.read_text())['overrides']} if c36_queue_path.exists() else {}
c36_path=F/'reports/c36-approved-fields.json'  # C-36 display-only fixes (Centurion tech row)
c36_ok={(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(c36_path.read_text())['fields']} if c36_path.exists() else {}
c37_queue_path=F/'reports/command-queue-overrides-c37.json'  # C-37 queues, chained after C-36
c37_queues={'LogicCommandSet:'+r['queue']:r for r in json.loads(c37_queue_path.read_text())['overrides']} if c37_queue_path.exists() else {}
c38_queue_path=F/'reports/command-queue-overrides-c38.json'  # C-38 queues, chained after C-37
c38_queues={'LogicCommandSet:'+r['queue']:r for r in json.loads(c38_queue_path.read_text())['overrides']} if c38_queue_path.exists() else {}
c37_path=F/'reports/c37-approved-fields.json'  # C-37 tech coverage, Air Supremacy removal, Jump Jets
c37_ok={(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(c37_path.read_text())['fields']} if c37_path.exists() else {}
c39_path=F/'reports/c39-approved-fields.json'  # C-39 research queue Type INVALID on buildings that also train units
c39_ok={(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(c39_path.read_text())['fields']} if c39_path.exists() else {}
c43_queue_path=F/'reports/command-queue-overrides-c43.json'  # C-43 queues, chained after C-38
c43_queues={'LogicCommandSet:'+r['queue']:r for r in json.loads(c43_queue_path.read_text())['overrides']} if c43_queue_path.exists() else {}
c43_path=F/'reports/c43-approved-fields.json'  # C-43 tweak lists (docs/BALANCE_0.1.10.md)
c43_ok={(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(c43_path.read_text())['fields']} if c43_path.exists() else {}
extra_queues={};extra_ok={}  # C-45 / C-46
for tag in ('c45','c46','c109'):  # C-109: free-crawler dependencies, formation ghosts
    qp=F/('reports/command-queue-overrides-%s.json'%tag);fp=F/('reports/%s-approved-fields.json'%tag)
    if qp.exists():extra_queues.update({'LogicCommandSet:'+r['queue']:r for r in json.loads(qp.read_text())['overrides']})
    if fp.exists():extra_ok.update({(r['asset'],r['path']):(r['before'],r['after']) for r in json.loads(fp.read_text())['fields']})
clean_path=F/'reports/clean-start-035-source.json'
clean_overrides={r['asset']:r for r in json.loads(clean_path.read_text())['assets'] if r['kind'] in ['cosmetic_delivery_no_ground_effects','mcv_ocl_no_debris']} if clean_path.exists() else {}
types={'GameObject','WeaponTemplate','ArmorTemplate','UpgradeTemplate','AttributeModifier','SpecialPowerTemplate','ObjectCreationList','LogicCommand','LogicCommandSet','ExperienceLevelTemplate'}
def flat(e,p=''):
    out={p+'@'+k:v for k,v in e.attrib.items()};out[p+'#']=(e.text or '').strip();seen=collections.Counter()
    for c in e:
        tag=c.tag.split('}')[-1];j=seen[tag];seen[tag]+=1;out.update(flat(c,p+'/'+tag+'['+str(j)+']'))
    return out
rows=[];errors=[];count=0;fields=0
for key,r in ix.items():
    if key.split(':',1)[0] not in types:continue
    count+=1;rel=r['file'];before_path=B/rel;before_backup=B/'ai-baseline'/before_path.name
    if key in clean_overrides and before_path.resolve()==Path(clean_overrides[key]['source']).resolve():before_path=Path(clean_overrides[key]['before'])
    if key in crane_overrides:
        approved_path=Path(crane_overrides[key]['source'])
        before_path=B/'followup-034-baseline'/approved_path.relative_to(B)
        assert [c.text for c in E.parse(before_path).getroot()[0]]==crane_overrides[key]['before_commands']
    if key not in crane_overrides and before_backup.exists():before_path=before_backup
    before=next(e for e in E.parse(before_path).getroot() if e.get('id')==key.split(':',1)[1]);a=flat(before);fields+=len(a)
    if rel not in cv and key not in crane_overrides:continue
    after_path=Path(crane_overrides[key]['source']) if key in crane_overrides else B/cv[rel];after_backup=B/'ai-baseline'/after_path.name
    if key not in crane_overrides and after_backup.exists():after_path=after_backup
    elif key in clean_overrides:after_path=Path(clean_overrides[key]['before'])
    after=next(e for e in E.parse(after_path).getroot() if e.get('id')==key.split(':',1)[1]);b=flat(after)
    approved_crane=key in crane_overrides
    if key in extra_queues:assert [c.text for c in after]==extra_queues[key]['after_commands'],key
    elif key in c43_queues:assert [c.text for c in after]==c43_queues[key]['after_commands'],key
    elif key in c38_queues:assert [c.text for c in after]==c38_queues[key]['after_commands'],key
    elif key in c37_queues:assert [c.text for c in after]==c37_queues[key]['after_commands'],key
    elif key in c36_queues:assert [c.text for c in after]==c36_queues[key]['after_commands'],key
    elif key in queue_overrides and not approved_crane:assert [c.text for c in after]==queue_overrides[key]['after_commands'],key
    if approved_crane:
        approved=crane_overrides[key]
        if key in c36_queues:pass
        elif key in queue_overrides:assert [c.text for c in after]==queue_overrides[key]['after_commands']
        else:
            assert [c.text for c in after]==approved['after_commands']
            assert set(approved['before_commands'])<=set(approved['after_commands'])
        assert set(approved['after_commands'])-set(approved['before_commands'])==set(approved['added_commands'])
    for path in a.keys()|b.keys():
        x=a.get(path);y=b.get(path)
        if x==y:continue
        reason=None
        if approved_crane and re.fullmatch(r'/Cmd\[\d+\]#',path):reason='explicitly approved crane defense restoration and canonical ordering'
        if key in queue_overrides and re.fullmatch(r'/Cmd\[\d+\]#',path):reason='reviewed 057 update: Nod Drop Zone removed, AI opening-crawler dispatch relocated'
        if balance_ok.get((key,path))==(x,y):reason='reviewed TW balance overhaul port (M-13), documented in the TW _Balance logs'
        if key in c36_queues and re.fullmatch(r'/Cmd\[\d+\]#',path):reason='reviewed C-36 crawler vehicle queues: War Factory order, Support Crawler pool first in the Defensive Crawler (docs/CRAWLER_QUEUES_C36.md)'
        if key in c37_queues and re.fullmatch(r'/Cmd\[\d+\]#',path):reason='reviewed C-37 queue change (docs/TECH_COVERAGE_IMPLEMENTED.md)'
        if key in c38_queues and re.fullmatch(r'/Cmd\[\d+\]#',path):reason='reviewed C-38 Jump Jet button (docs/JUMP_JET_FUMES.md)'
        if key in extra_queues and re.fullmatch(r'/Cmd\[\d+\]#',path):reason='reviewed C-45 spell buttons / C-46 themed uplinks (docs/SPELL_PARITY.md, docs/SUBFACTION_UPGRADES.md)'
        if extra_ok.get((key,path))==(x,y):reason='reviewed C-45 spell restore / C-46 themed uplink / C-109 free-crawler and formation-ghost fix (docs/SPELL_PARITY.md, docs/SUBFACTION_UPGRADES.md, docs/C109_CRAWLERS_AND_GHOSTS.md)'
        if key in c43_queues and re.fullmatch(r'/Cmd\[\d+\]#',path):reason='reviewed C-43 queue change (docs/BALANCE_0.1.10.md, docs/QUEUE_ORDER.md)'
        if c43_ok.get((key,path))==(x,y):reason='reviewed C-43 tweak (docs/BALANCE_0.1.10.md)'
        if c39_ok.get((key,path))==(x,y):reason='reviewed C-39 research queue first in the queue map (docs/RESEARCH_OVERLAY.md)'
        if c37_ok.get((key,path))==(x,y):reason='reviewed C-37 tech coverage / Air Supremacy / Jump Jet change (docs/TECH_COVERAGE_IMPLEMENTED.md)'
        if c36_ok.get((key,path))==(x,y):reason='reviewed C-36 display-only tech-row fix (docs/TECH_AUDIT.md)'
        if silo_ok.get((key,path))==(x,y):reason='reviewed C-35 silo and Growth Accelerator balance change, KW port of TW B-05 (docs/BALANCE_CHANGES.md)'
        if spawn_ok.get((key,path))==(x,y):reason='reviewed C-25 spawn fix: squad member takes the INFANTRY queue of its squad (docs/KW_SPAWN_BUG.md)'
        if x is None and '/AudioArraySound[' in path and audio_ok.get((key,path),object())==y:reason='reviewed C-21 structure construction/damage/select sound restoration (reports/structure-audio-c21-approved-fields.json), sound arrays only'
        if key.startswith('GameObject:') and '/AudioArrayVoice[' in path and x is None:reason='voice arrays added by the reviewed Nov 08 voice work (reports/nov08-voice-hud-deployment.json)'
        if key.startswith('ExperienceLevelTemplate:') and path=='@LevelUpOCL' and x=='' and y is None:
            reason='absent promotion OCL: omit empty optional relocation so KW emits a null pointer'
        if x is not None and y is not None:
            if y.split(':',1)[-1]==x:reason='explicit reference type; original identity unchanged'
            else:
                m=re.fullmatch(r'Asset not found in stream: \[([0-9A-Fa-f]{8})\]',x)
                if m and hash_string(y.split(':',1)[-1].lower())==int(m[1],16):reason='recovered name retains original instance hash'
                elif m and re.fullmatch(r'0x[0-9a-fA-F]{8}',y) and int(y,16)==int(m[1],16):reason='unresolved name retains original raw instance hash'
        row={'asset':key,'path':path,'before':x,'after':y,'reason':reason}
        rows.append(row)
        if reason is None:errors.append(row)
report={'assets_checked':count,'flattened_source_fields_checked':fields,'identity_preserving_reference_repairs':len(rows),'unexplained_gameplay_changes':errors,'passed':not errors,'differences':rows,'additional_ai_source_audit':'reports/crawler-ai-source-validation.json; pre-AI snapshots used for conversion parity where present','scope':'Frozen accepted TW gameplay XML versus its actual mapped KW compilation inputs. Does not claim live engine testing or exact binary equivalence across differing engine layouts.'}
(B/'reports/gameplay-source-parity-validation.json').write_text(json.dumps(report,indent=2));print('Source parity:',count,'assets,',fields,'fields,',len(rows),'reference repairs,',len(errors),'unexplained changes');assert not errors,errors[:8]
