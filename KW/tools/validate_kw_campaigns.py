"""Differential checks on all campaign maps and their compiled patch streams."""
from pathlib import Path
import sys,json,collections,struct
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build'
from campaign_maps import effective,read,unpack_map,players,active_stream,Reader,props
from campaign_script_reader import walk,actions
from manifest import read_manifest
from stream_io import load,key
inv=json.loads((B/'reports/kw-mode-inventory.json').read_text());patch=json.loads((B/'reports/kw-campaign-patch-validation.json').read_text());assert patch['complete']
entries=effective(Path(inv['configuration']),[]);sources={m['path']:m for m in inv['maps']}
available={key(a) for a in read_manifest(B/'candidate/data/static_mod.manifest')[1] if a['binary_bytes']}
for p in (B/'reference/KW').glob('*.manifest'):
    if any(s in p.name.lower() for s in ['__data_static_common','__data_static_l_common','__data_global_common','__data_global_english']):available.update(key(a) for a in read_manifest(p)[1])
core_block=next(a for a in read_manifest(B/'candidate/data/static_mod.manifest')[1] if a['name']=='GameObject:FR_CampaignAIBlocker')
rows=[];errors=[];baseline_gaps=[]
for item in patch['maps']:
    name=item['map'];before=unpack_map(read(sources[name]['source']));after=unpack_map((B/'candidate'/name).read_bytes())
    assert all(after[1][k]==v for k,v in before[1].items()),name
    assert players(before[1],before[3])==players(after[1],after[3]),name
    bc={c['name']:c for c in before[3]};ac={c['name']:c for c in after[3]};assert bc.keys()==ac.keys()
    changed=[]
    for n,c in bc.items():
        if c['data']!=ac[n]['data']:changed.append(n)
        if n not in ['ObjectsList','AssetList','PlayerScriptsList']:assert c['data']==ac[n]['data'],(name,n)
    assert ac['ObjectsList']['data'].startswith(bc['ObjectsList']['data'])
    assert ac['AssetList']['data'][4:4+len(bc['AssetList']['data'])-4]==bc['AssetList']['data'][4:]
    oldacts=list(actions(walk(bc['PlayerScriptsList']['data'],before[1])));newacts=list(actions(walk(ac['PlayerScriptsList']['data'],after[1])))
    oldcount=collections.Counter((a['kind'],a['version'],a['body']) for a in oldacts);newcount=collections.Counter((a['kind'],a['version'],a['body']) for a in newacts)
    assert not oldcount-newcount,(name,'original script actions lost')
    protected=[a for a in newacts if a['action']=='PLAYER_SPECIAL_POWER_AVAILABILITY' and any('FreeCrawler' in x.get('text','') or 'Requisitions' in x.get('text','') or 'Supply' in x.get('text','') or 'FreePortal' in x.get('text','') for x in a['args'])]
    assert not protected,(name,'free/supply power restricted')
    oh,oa,ea,_=active_stream('KW',name,entries)
    h,aa=load(B/'candidate'/name.rsplit('/',1)[0]/item['stream']);local={key(a) for a in ea.values()}|{key(a) for a in aa if a['bin']}|available
    assert h['stream_references_raw']==oh['stream_references_raw'],(name,'native stream inheritance changed')
    original_edges={(a['name'],f'{t:08x}:{i:08x}') for a in list(ea.values())+oa for t,i in a['references']}
    for a in aa:
        if not a['bin']:continue
        for t,i in a['references']:
            ref=f'{t:08x}:{i:08x}'
            if ref not in local:
                row={'map':name,'asset':a['name'],'missing_reference':ref}
                if (a['name'],ref) in original_edges:baseline_gaps.append(row)
                else:errors.append(row)
        for kind in ['imp','relo']:
            if not a[kind]:continue
            vals=list(struct.unpack('<'+'I'*(len(a[kind])//4),a[kind]));assert vals.pop()==0xffffffff
            for p in vals:
                assert p+4<=len(a['bin']),(name,a['name'],kind,p)
                v=struct.unpack_from('<I',a['bin'],p)[0]
                assert v<(len(a['references']) if kind=='imp' else len(a['bin'])+1),(name,a['name'],kind,p,v)
    original_gm=next(a for a in ea.values() if a['name'].startswith('GameMap:'));new_gm=next(a for a in aa if a['name']==original_gm['name']);ob=original_gm['bin'];nb=new_gm['bin']
    assert nb[:20]==ob[:20] and nb[28:len(ob)]==ob[28:]
    # Independently verify all nonhuman faction owners have both raw-map and
    # compiled blockers; never infer coverage from the patcher's report alone.
    people=players(before[1],before[3])
    expected={p['playerName'] for p in people if p.get('playerName') and not p.get('playerIsHuman') and p.get('playerFaction') not in ['FactionNeutral','FactionCivilian']}
    raw_owners=[];reader=Reader(ac['ObjectsList']['data'])
    while reader.pos<len(reader.b):
        _,_,length=reader.unpack('IHI');end=reader.pos+length
        reader.pos+=20;typ=reader.string();properties=props(reader,after[1]);assert reader.pos==end
        if typ=='FR_CampaignAIBlocker':raw_owners.append(properties['originalOwner'][1].split('/team')[0])
    unit_count,unit_ptr=struct.unpack_from('<II',nb,20);compiled_owners=[]
    for i in range(unit_count):
        ptr=unit_ptr+i*56;ref=struct.unpack_from('<I',nb,ptr+4)[0]
        if ref>=len(new_gm['references']):continue
        type_id,instance_id=new_gm['references'][ref]
        # GameObject instance id is the normalized SAGE hash from core metadata.
        if instance_id==int(core_block['instance_id'],16):
            size,start=struct.unpack_from('<II',nb,ptr+36);compiled_owners.append(nb[start:start+size].decode('ascii'))
    assert set(raw_owners)==expected and len(raw_owners)==len(expected),(name,'raw AI blocker ownership',raw_owners,expected)
    assert set(compiled_owners)==expected and len(compiled_owners)==len(expected),(name,'compiled AI blocker ownership',compiled_owners,expected)
    row={'map':name,'changed_raw_chunks':changed,'original_script_actions_preserved':len(oldacts),'new_script_actions':len(newacts)-len(oldacts),'native_player_definitions_preserved':True,'original_game_map_bytes_preserved_except_unit_list_header':True,'protected_powers_restricted':False,'compiled_payloads':sum(bool(a['bin']) for a in aa),'all_ai_owners_blocked_raw_and_compiled':sorted(expected),'human_owners_untouched':True}
    rows.append(row);print(name.split('/')[-1],'preserved actions',len(oldacts),'new actions',row['new_script_actions'],flush=True)
report={'maps':rows,'introduced_missing_strong_references':errors,'native_map_references_outside_static_global_catalogue':baseline_gaps,'native_reference_note':'Native GameMap/WorldBuilder and metagame dependencies retain their original stream inheritance. These pre-existing references are distinguished from new addon dependencies; the shared addon has its own complete runtime closure audit.','passed':not errors,'campaign_missions':13,'tutorials':1,'live_tested':False}
(B/'reports/kw-campaign-differential-validation.json').write_text(json.dumps(report,indent=2));assert not errors,errors[:10]
print('All campaign differential, ownership, dependency and pointer checks passed')
