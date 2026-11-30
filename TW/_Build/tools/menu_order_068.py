"""Shared, roster-preserving ordering for construction/production menus."""
import copy,struct,zlib
from progression_authoring_037 import D,t,cfg

CASE={k.lower():v for k,v in D.items()}
BUILD_TYPES={'UNIT_BUILD','CONSTRUCTION_YARD_CONSTRUCT'}

def describe(command):
    cmd=CASE.get(('LogicCommand:'+command).lower())
    if cmd is None or cmd.get('Type') not in BUILD_TYPES:return None
    obj=CASE.get(('GameObject:'+str(cmd.findtext(t('Object')))).lower())
    if obj is None:raise AssertionError(('missing production object',command))
    side=obj.get('Side','').lower();queue=obj.get('ProductionQueueType','INVALID')
    name=obj.get('id').lower().removesuffix('pvegamemode')
    return side+'/'+queue,name

def ordered(commands,canonical=None):
    canonical=canonical if canonical is not None else cfg['menu_order_068']['canonical']
    ranks={group:{name:i for i,name in enumerate(names)} for group,names in canonical.items()}
    groups={};result=list(commands)
    for i,command in enumerate(commands):
        data=describe(command)
        if data is not None:groups.setdefault(data[0],[]).append((i,command,data[1]))
    for group,entries in groups.items():
        assert all(name in ranks[group] for _,_,name in entries),(group,entries)
        values=sorted(entries,key=lambda x:ranks[group][x[2]])
        for (position,_,_),(_,command,_) in zip(entries,values):result[position]=command
    if cfg.get('crawler_roles_112'):
        for fam in ['GDI','NOD']:
            if cfg['uplinks'][fam+'Infantry']['command'] not in commands:continue
            positions=[i for i,c in enumerate(result) if describe(c) and describe(c)[0]==fam.lower()+'/VEHICLE']
            values=[result[i] for i in positions]
            last=[c for c in values if describe(c)[1]==fam.lower()+'mcv']
            values=[c for c in values if c not in last]+last
            for i,c in zip(positions,values):result[i]=c
    return result

def reorder_binary(asset,commands_by_ref):
    """Only permute live command indices; retain header, refs and import tables."""
    count,table=struct.unpack_from('<II',asset['bin'],4)
    indices=[struct.unpack_from('<I',asset['bin'],table+4*i)[0] for i in range(count)]
    names=[commands_by_ref[tuple(asset['references'][i])] for i in indices]
    wanted=ordered(names)
    if names==wanted:return asset,None
    positions={}
    for name,index in zip(names,indices):positions.setdefault(name,[]).append(index)
    a=copy.deepcopy(asset);b=bytearray(a['bin'])
    for i,name in enumerate(wanted):struct.pack_into('<I',b,table+4*i,positions[name].pop(0))
    a['bin']=bytes(b);a['instance_hash']=f'{zlib.crc32(b):08x}'
    assert sorted(names)==sorted(wanted)
    return a,{'commandset':asset['name'],'before':names,'after':wanted}
