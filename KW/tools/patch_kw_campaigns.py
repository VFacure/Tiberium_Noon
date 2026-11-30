"""Adapt every native KW campaign map without resaving terrain or objectives.

The existing TW provider insertion and restriction controllers are reused with
verified KW layouts. Core gameplay remains in the shared stream. Mission-local
building roots retain their health, power, scripting and objective properties.
"""
from pathlib import Path
import sys,json,copy,struct,zlib,collections
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build'
from campaign_maps import effective,active_stream,read,unpack_map,players,Reader,props
from stream_io import load_selected,write,key
from kw_behavior_merge import merge_behaviors
from kw_map_providers import append_provider,raw_helper
from kw_campaign_restrictions import patch_scripts
from kw_provider_keep import keep_providers
from manifest import read_manifest

def refresh(a):a['instance_hash']=f'{zlib.crc32(a["bin"]):08x}';return a
def free_research(a):
    a=copy.deepcopy(a);b=bytearray(a['bin']);assert struct.unpack_from('<fI',b,40)==(5.,2000)
    struct.pack_into('<I',b,44,0);a['bin']=bytes(b);return refresh(a)
def place(raw,person,bounds):
    _,names,_,chunks=unpack_map(raw);r=Reader(next(c for c in chunks if c['name']=='ObjectsList')['data'])
    owner=person['playerName'];owned=[]
    while r.pos<len(r.b):
        _,_,length=r.unpack('IHI');end=r.pos+length;x,y,z,angle,road=r.unpack('ffffI');kind=r.string();ps=props(r,names);assert r.pos==end
        team=ps.get('originalOwner',(None,''))[1]
        if team.lower().startswith(owner.lower()+'/') and bounds[0]<=x<=bounds[2] and bounds[1]<=y<=bounds[3]:owned.append((x,y,z))
    return owned[0] if owned else ((bounds[0]+bounds[2])/2,(bounds[1]+bounds[3])/2,0.)
def replace_local(assets,a):
    i=next((i for i,x in enumerate(assets) if key(x)==key(a)),None)
    if i is None:assets.append(a)
    else:assets[i]=a
def command_refs(a):
    n,p=struct.unpack_from('<II',a['bin'],4)
    return [tuple(a['references'][struct.unpack_from('<I',a['bin'],p+4*i)[0]]) for i in range(n)]
def preserve_queue_omissions(final,local,stock):
    removed=set(command_refs(stock))-set(command_refs(local));a=copy.deepcopy(final)
    n,p=struct.unpack_from('<II',a['bin'],4);keep=[i for i,r in enumerate(command_refs(a)) if r not in removed]
    if len(keep)==n:return a
    b=bytearray(a['bin']);old=p
    while len(b)%4:b.append(0)
    table=len(b)
    for i in keep:b.extend(a['bin'][old+4*i:old+4*i+4])
    struct.pack_into('<II',b,4,len(keep),table)
    imp=list(struct.unpack('<'+'I'*(len(a['imp'])//4),a['imp']));assert imp.pop()==0xffffffff
    imp.extend(table+4*i for i in range(len(keep)));a['imp']=struct.pack('<'+'I'*(len(set(imp))+1),*sorted(set(imp)),0xffffffff)
    a['bin']=bytes(b);return refresh(a)

if __name__=='__main__':
    inv=json.loads((B/'reports/kw-mode-inventory.json').read_text());entries=effective(Path(inv['configuration']),[])
    cfg=json.loads((B/'inputs/tw-roster-r6.json').read_text());uplinks={r['upgrade'] for r in cfg['uplinks'].values()}
    alias_cfg=json.loads((B/'reports/campaign-structure-alias-authoring.json').read_text());aliases={r['object']:r for r in alias_cfg['aliases']}
    # Read only gameplay payloads, never the multi-gigabyte audio/model buffers.
    pick=lambda a:a['name'].startswith(('GameObject:','LogicCommandSet:')) or a['name'].split(':',1)[-1] in uplinks
    _,aa=load_selected(B/'candidate/data/static_mod.manifest',pick);core={a['name']:a for a in aa if a['bin']}
    mode_build=json.loads((B/'reports/runtime-assembly-audit.json').read_text())['mode_build']
    _,aa=load_selected(B/mode_build/'ModeDefinitions_mod.manifest',pick);core.update({a['name']:a for a in aa if a['bin']})
    stocksets={}
    snapshot=B/'inputs/kw-stock-commandsets/stock.manifest'
    if snapshot.exists():
        _,aa=load_selected(snapshot,lambda a:True);stocksets.update({a['name']:a for a in aa})
    else:
        for v,s,n in [('1.0','StaticStream','static_common'),('1.1','patch1','static_common_1'),('1.2','patch2','static_common_2')]:
            _,aa=load_selected(B/f'inputs/kw-runtime/{v}/{s}/data/{n}.manifest',lambda a:a['name'].startswith('LogicCommandSet:') and a['binary_bytes'])
            stocksets.update({a['name']:a for a in aa})
    audit=json.loads((B/'reports/kw-mode-map-audit.json').read_text());bounds={m['map']:m['terrain_world_rectangle'] for m in audit['maps']}
    report=[];out=B/'candidate'
    for m in inv['maps']:
        if m['mode'] not in ['campaign','tutorial']:continue
        name=m['path'];raw,names,start,chunks=unpack_map(read(m['source']));people=players(names,chunks)
        human=[p for p in people if p.get('playerIsHuman') and p.get('playerFaction') not in ['FactionNeutral','FactionCivilian']]
        assert human,name
        h,assets,ea,stream=active_stream('KW',name,entries);assets=copy.deepcopy(assets);changed=[];placements=[];provider_labels={}
        gm=next(a for a in ea.values() if a['name'].startswith('GameMap:'))
        for j,person in enumerate(human):
            faction=person['playerFaction'].removeprefix('Faction');family=next((f for f,fs in [('GDI',['GDI','SteelTalons','ZOCOM']),('NOD',['NOD','BlackHand','MarkedOfKane']),('Alien',['Alien','Reaper17','Traveler59'])] if faction in fs),None)
            assert family,person
            owner=person['playerName'];team=owner+'/team'+owner
            assert ('team'+owner).encode() in next(c for c in chunks if c['name']=='Teams')['data'],(name,team)
            pos=place(raw,person,bounds[name]);providers=['FSC_FreeCrawlerProvider'+family,cfg['emergency_requisitions']['families'][family]['provider']]
            for k,pn in enumerate(providers):
                provider=core['GameObject:'+pn];label=f'FR_CampaignChoice_{j}_{k}'
                gm=append_provider(gm,provider,owner,team,zlib.crc32(label.encode()),position=pos)
                raw=raw_helper(raw,names,start,chunks,provider,owner,team,label,position=pos);raw,names,start,chunks=unpack_map(raw)
                placements.append({'player':owner,'provider':pn,'position':pos,'inside_terrain':True,'label':label})
                provider_labels.setdefault(owner,[]).append(label)
        ai_blocks=[]
        if 'GameObject:FR_CampaignAIBlocker' in core:
            for j,person in enumerate(people):
                if person.get('playerIsHuman') or not person.get('playerName') or person.get('playerFaction') in ['FactionNeutral','FactionCivilian']:continue
                owner=person['playerName'];team=owner+'/team'+owner
                assert ('team'+owner).encode() in next(c for c in chunks if c['name']=='Teams')['data'],(name,team)
                provider=core['GameObject:FR_CampaignAIBlocker'];label='FR_CampaignAIBlock_'+str(j);pos=place(raw,person,bounds[name])
                gm=append_provider(gm,provider,owner,team,zlib.crc32(label.encode()),position=pos)
                raw=raw_helper(raw,names,start,chunks,provider,owner,team,label,position=pos);raw,names,start,chunks=unpack_map(raw)
                ai_blocks.append({'player':owner,'provider':'FR_CampaignAIBlocker','position':pos,'human':False})
        replace_local(assets,gm);changed.append(gm['name'])
        for u in uplinks:replace_local(assets,free_research(core['UpgradeTemplate:'+u]));changed.append('UpgradeTemplate:'+u)
        # A local spellbook must retain native story powers while receiving all
        # finalized Firestorm managers and the no-MCV tactical bootstrap hook.
        spell='GameObject:PlayerSpellBook'
        if spell in ea:
            patched,detail=merge_behaviors(ea[spell],core[spell]);replace_local(assets,patched)
        else:replace_local(assets,copy.deepcopy(core[spell]));detail={'shared_final_spellbook':True}
        changed.append(spell);buildings=[];queues=[]
        for an,a in ea.items():
            if an.startswith('LogicCommandSet:') and an in core:
                # Keep the mission's removed native commands removed. Only
                # actual mission-local sets are touched; all other queues inherit.
                c=preserve_queue_omissions(core[an],a,stocksets[an]) if an in stocksets else copy.deepcopy(core[an])
                replace_local(assets,c);queues.append(an);changed.append(an)
            if not an.startswith('GameObject:') or an not in core or an==spell:continue
            obj=an.split(':',1)[1];donor=core[an]
            # Explicit production buildings and MCV hosts only. Combat-unit
            # mission variants, escorts and objective transports stay untouched.
            eligible=obj in aliases or any(obj==r for r in ['GDIMCV','GDIConstructionYard','NODMCV','NODConstructionYard','AlienMCV','AlienDronePlatform','NODOperationsCenter','NODSecretShrine','NODTechAssemblyPlant','GDIPowerPlant','NODPowerPlant','GDIIonCannonControl'])
            if not eligible:continue
            patched,d=merge_behaviors(a,donor)
            b=bytearray(patched['bin']);b[168:172]=donor['bin'][168:172];patched['bin']=bytes(b)
            if obj in aliases:
                count,p=struct.unpack_from('<II',donor['bin'],452);assert count==1
                while len(b)%4:b.append(0)
                table=len(b);b.extend(donor['bin'][p:p+4]);struct.pack_into('<II',b,452,1,table)
                rel=list(struct.unpack('<'+'I'*(len(patched['relo'])//4),patched['relo']));assert rel.pop()==0xffffffff;rel.append(456)
                patched['relo']=struct.pack('<'+'I'*(len(set(rel))+1),*sorted(set(rel)),0xffffffff);patched['bin']=bytes(b)
            refresh(patched);replace_local(assets,patched);buildings.append({'object':an,**d});changed.append(an)
        raw,assets,locks=patch_scripts(raw,assets,ea)
        # C-109: a mission that hands a human's whole default team to another player gives the providers straight back.
        raw,assets,kept=keep_providers(raw,assets,ea,provider_labels)
        target=out/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        write(target.parent/stream,assets,streamrefs=h['stream_references_raw'].encode('latin1'),types_hash=h['types_hash'],inherited_header=h)
        version=name.rsplit('/',1)[0]+'/map.version'
        if version in entries:(target.parent/'map.version').write_bytes(read(entries[version]))
        report.append({'map':name,'mode':m['mode'],'stream':stream,'provider_placements':placements,'ai_crawler_blocks':ai_blocks,'free_uplink_research_count':6,'spellbook':detail,'local_buildings':buildings,'local_queues':queues,'locks':locks,'providers_kept':kept,'changed_assets':sorted(set(changed+locks['changed_assets']+kept['changed_assets'])),'mission_combat_units_retained':True})
        (B/'reports/kw-campaign-patch-validation.json').write_text(json.dumps({'maps':report,'complete':False,'live_tested':False},indent=2))
        print(name.split('/')[-1],'providers',len(placements),'locks',locks['controllers'],'buildings',len(buildings),flush=True)
    assert len(report)==14
    (B/'reports/kw-campaign-patch-validation.json').write_text(json.dumps({'maps':report,'complete':True,'live_tested':False},indent=2))
    print('Patched all 13 KW campaign missions and the tutorial')
