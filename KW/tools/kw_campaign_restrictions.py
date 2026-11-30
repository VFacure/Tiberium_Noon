"""Mirror native campaign locks without touching free crawlers or Supply Requisitions.

Original actions set private script flags. Two small controllers per affected
player/power combine those flags, preserving later unlocks and independent bans.
Reused from finalized TW campaign_restrictions_069.py. KW ordinals are
independently checked against 585 SET_FLAG actions, 233 availability actions,
and 452 FLAG conditions in the stock KW campaign.
Raw WorldBuilder scripts and their compiled GameScriptList bindings are patched
together. No mission condition, original action or original reference is removed.
"""
from campaign_maps import unpack_map,players,Reader
from campaign_script_reader import walk,actions,arguments,hash_name
from pathlib import Path
import json
B=Path(__file__).resolve().parents[1]/"_Build"
cfg=json.loads((B/"inputs/tw-roster-r6.json").read_text())
# Include real KW subfaction identities for each native role.
from manifest import read_manifest
available=set()
for _p in (B/"reference/KW").glob("*.manifest"):
    available.update(a["name"].split(":",1)[1] for a in read_manifest(_p)[1] if a["name"].startswith("GameObject:"))
for _r in cfg.get("fixes_069",{}).get("campaign_rules",{}).values():
    _names=_r["counterparts"]+[_r["producer"]]
    for _n in list(_names):
        for _family,_variants in [("GDI",["SteelTalons","ZOCOM"]),("NOD",["BlackHand","MarkedOfKane"]),("Alien",["Reaper17","Traveler59"])]:
            if _n.startswith(_family):
                for _f in _variants:
                    _alias=_f+_n[len(_family):]
                    if _alias in available and _alias not in _r["counterparts"]:_r["counterparts"].append(_alias)
import struct,copy,zlib,collections

U=lambda b,p:struct.unpack_from('<I',b,p)[0]
def raw_string(s):b=s.encode('cp1252');return struct.pack('<H',len(b))+b
def argument(typ,text='',integer=0):return struct.pack('<Iif',typ,integer,0.)+raw_string(text)

def patch_scripts(raw,assets,effective):
    rules=cfg.get('fixes_069',{}).get('campaign_rules',{})
    if not rules:return raw,assets,{'controllers':0,'source_events':0,'changed_assets':[]}
    _,names,_,chunks=unpack_map(raw);ps=next((c for c in chunks if c['name']=='PlayerScriptsList'),None)
    if ps is None:return raw,assets,{'controllers':0,'source_events':0,'changed_assets':[]}
    lists=walk(ps['data'],names);player_rows=players(names,chunks);assert len(lists)==len(player_rows)
    relevant=[p for p in player_rows if p['playerName'] and p.get('playerFaction') not in ['FactionNeutral','FactionCivilian']]
    actual={p['playerName'].lower():p['playerName'] for p in relevant}
    local={p['playerName'].lower() for p in relevant if p.get('playerIsHuman')}
    all_targets={}
    for power,r in rules.items():
        all_targets[power]={('power',x.lower()) for x in r['equivalent_powers']}|{('object',x.lower().removesuffix('pvegamemode')) for x in r['counterparts']+[r['producer']]}|{('all','')}
    used_sources=set().union(*all_targets.values());sources=[];flags={};edits={}
    for a in actions(lists):
        if not a['enabled']:continue
        args=a['args'];action=a['action'];source=None
        if action=='PLAYER_SPECIAL_POWER_AVAILABILITY':source=('power',args[1]['text'].lower());banned=args[2]['text'].lower()!='available'
        elif action=='ALLOW_DISALLOW_ONE_BUILDING':source=('object',args[1]['text'].lower().removesuffix('pvegamemode'));banned=not bool(args[2]['integer'])
        elif action=='ALLOW_DISALLOW_ALL_BUILDINGS':source=('all','');banned=not bool(args[1]['integer'])
        if source not in used_sources:continue
        owner=args[0]['text'].lower()
        if owner=='<all players>':owner='*'
        elif owner=='<local player>':owner='@local'
        elif owner not in actual:continue
        key=(owner,*source);flag=flags.setdefault(key,'FSC069_Ban_'+format(hash_name('|'.join(key)),'08x'))
        edit=(a['owner'],a['path'],a['start']);assert edit not in edits;edits[edit]=(flag,banned)
        sources.append({'owner':owner,'source':source,'flag':flag,'banned':banned,'path':a['path'],'action':action})
    controls=[]
    for owner,name in actual.items():
        for power,targets in all_targets.items():
            bans=sorted({flag for (who,kind,target),flag in flags.items() if (kind,target) in targets and (who in ['*',owner] or who=='@local' and owner in local)})
            if not bans:continue
            cache='FSC069_Dirty_'+format(hash_name(owner+'|'+power),'08x')
            for restricted in [True,False]:
                label='FSC069 '+('Lock ' if restricted else 'Unlock ')+format(hash_name(owner+'|'+power),'08x')
                controls.append({'name':label,'owner':name,'power':power,'flags':bans,'cache':cache,'restricted':restricted})
    if not controls:return raw,assets,{'controllers':0,'source_events':0,'changed_assets':[]}
    edits={key:(flag,banned,sorted({c['cache'] for c in controls if flag in c['flags']})) for key,(flag,banned) in edits.items()}
    index={n:i for i,n in names.items()}
    def key(name):
        if name not in index:index[name]=max(names)+1;names[index[name]]=name
        return index[name]
    def chunk(name,version,body):return struct.pack('<IHI',key(name),version,len(body))+body
    def action(name,ordinal,args,kind='ScriptAction'):
        return chunk(kind,3,struct.pack('<III',ordinal,(key(name)<<8)|3,len(args))+b''.join(args)+struct.pack('<I',1))
    def flag_action(flag,value,kind='ScriptAction'):return action('SET_FLAG',1,[argument(5,flag),argument(8,integer=int(value))],kind)
    def condition(flag,value):
        body=struct.pack('<III',2,(key('FLAG')<<8)|3,2)+argument(5,flag)+argument(8,integer=int(value))+struct.pack('<II',1,0)
        return chunk('Condition',6,body)
    def controller(c):
        ors=[]
        if c['restricted']:
            ors=[chunk('OrCondition',1,condition(c['cache'],True)+condition(flag,True)) for flag in c['flags']]
        else:ors=[chunk('OrCondition',1,condition(c['cache'],True)+b''.join(condition(flag,False) for flag in c['flags']))]
        acts=action('PLAYER_SPECIAL_POWER_AVAILABILITY',633,[argument(11,c['owner']),argument(31,c['power']),argument(81,'Hidden' if c['restricted'] else 'Available')])+flag_action(c['cache'],False)
        header=raw_string(c['name'])+raw_string('')*3+bytes([1,0,1,1,1,0])+struct.pack('<I',0)+bytes([0,0])+struct.pack('<iB',0,0)+raw_string('')+raw_string('ALL')
        return chunk('Script',4,header+b''.join(ors)+acts)
    metadata_edits=collections.defaultdict(dict)
    def rebuild(rows):
        out=[]
        for r in rows:
            body=r['body']
            if 'children' in r:
                children=r['children'];body=body[:r['children_offset']]+rebuild(children)
                if r['kind']=='Script':
                    position=0;changes={}
                    for a in children:
                        if a['kind'] not in ['ScriptAction','ScriptActionFalse']:continue
                        change=edits.get((a['owner'],a['path'],a['start']))
                        if change:changes[position]=[hash_name('SET_FLAG')]*(1+len(change[2]))
                        position+=1
                    if changes:metadata_edits[r['owner']][hash_name(r['label'].lower())]={'edits':changes,'before':[hash_name(a['action'].upper()) for a in children if a['kind'] in ['ScriptAction','ScriptActionFalse']]}
                if r['kind']=='ScriptList' and r['owner']==0:body+=b''.join(controller(c) for c in controls)
            out.append(chunk(r['kind'],r['version'],body))
            change=edits.get((r['owner'],r['path'],r['start'])) if r['kind'] in ['ScriptAction','ScriptActionFalse'] else None
            if change:
                out.append(flag_action(change[0],change[1],kind=r['kind']))
                out.extend(flag_action(dirty,True,kind=r['kind']) for dirty in change[2])
        return b''.join(out)
    new_scripts=rebuild(lists)
    # Reparse immediately: each serialized action/argument must remain valid.
    parsed=walk(new_scripts,names)
    for a in actions(parsed):arguments(a['body'],a['version'],names)
    header=b'CkMp'+struct.pack('<I',len(names))+b''.join(bytes([len(s.encode('ascii'))])+s.encode('ascii')+struct.pack('<I',i) for i,s in names.items())
    new_raw=header+b''.join(struct.pack('<IHI',c['index'],c['version'],len(new_scripts if c['name']=='PlayerScriptsList' else c['data']))+(new_scripts if c['name']=='PlayerScriptsList' else c['data']) for c in chunks)
    checked=unpack_map(new_raw)
    assert players(checked[1],checked[3])==player_rows
    for x,y in zip(chunks,checked[3]):
        if x['name']!='PlayerScriptsList':assert x['data']==y['data']
    changed=[];result=list(assets)
    for owner in set(metadata_edits)|{0}:
        name=player_rows[owner]['playerName'] or '_neutral_';key_name='GameScriptList:'+name
        source=next((a for a in result if a['name'].lower()==key_name.lower() and a['bin']),None)
        if source is None:source=next(a for k,a in effective.items() if k.lower()==key_name.lower())
        patched=patch_metadata(source,metadata_edits.get(owner,{}),controls if owner==0 else [])
        i=next((i for i,a in enumerate(result) if a['name']==source['name']),None)
        if i is None:result.append(patched)
        else:result[i]=patched
        changed.append(source['name'])
    return new_raw,result,{'controllers':len(controls),'source_events':len(sources),'changed_assets':changed,'sources':sources,'power_controllers':controls,'protected_powers_untouched':True,'original_script_conditions_and_actions_preserved':True,'other_map_chunks_preserved':True}

def patch_metadata(asset,changes,controls):
    a=copy.deepcopy(asset);b=bytearray(a['bin']);relos=list(struct.unpack('<'+'I'*(len(a['relo'])//4),a['relo']));assert relos.pop()==0xffffffff
    found=set()
    def allocate(data):
        while len(b)%4:b.append(0)
        p=len(b);b.extend(data);return p
    def visit(group):
        count,table=struct.unpack_from('<II',b,group+4)
        for j in range(count):
            script=table+12*j;identity=U(b,script)
            if identity not in changes:continue
            assert identity not in found;found.add(identity);plan=changes[identity];n,p=struct.unpack_from('<II',b,script+4)
            assert [U(b,p+12*i) for i in range(n)]==plan['before'],(asset['name'],identity,'metadata differs from raw actions')
            records=[];old_pointers=[]
            for i in range(n):
                records.append(bytes(b[p+12*i:p+12*(i+1)]));old_pointers.append(bool(U(b,p+12*i+8)))
                for kind in plan['edits'].get(i,[]):records.append(struct.pack('<III',kind,0,0));old_pointers.append(False)
            q=allocate(b''.join(records));struct.pack_into('<II',b,script+4,len(records),q);relos.append(script+8)
            relos.extend(q+12*i+8 for i,yes in enumerate(old_pointers) if yes)
        n,p=struct.unpack_from('<II',b,group+12)
        for i in range(n):visit(p+20*i)
    root=U(b,4);visit(root);assert found==set(changes),(asset['name'],set(changes)-found)
    if controls:
        n,p=struct.unpack_from('<II',b,root+4);records=[bytes(b[p+12*i:p+12*(i+1)]) for i in range(n)]
        for control in controls:
            actions=allocate(struct.pack('<III',hash_name('PLAYER_SPECIAL_POWER_AVAILABILITY'),0,0)+struct.pack('<III',hash_name('SET_FLAG'),0,0))
            records.append(struct.pack('<III',hash_name(control['name'].lower()),2,actions))
        q=allocate(b''.join(records));struct.pack_into('<II',b,root+4,len(records),q);relos.append(root+8)
        relos.extend(q+12*i+8 for i in range(len(records)) if U(b,q+12*i+8))
    assert all(p+4<=len(b) for p in relos)
    a['bin']=bytes(b);a['relo']=struct.pack('<'+'I'*(len(set(relos))+1),*sorted(set(relos)),0xffffffff);a['instance_hash']=format(zlib.crc32(b),'08x')
    assert a['references']==asset['references'] and a['imp']==asset['imp'];return a
