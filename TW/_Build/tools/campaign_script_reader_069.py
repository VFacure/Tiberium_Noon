"""Strict raw WorldBuilder script reader. Layout: OpenSAGE Scripting/*.cs."""
from campaign_maps import Reader
import struct

def arguments(body,version,names,condition=False):
    r=Reader(body);kind=r.unpack('I');key=r.unpack('I') if version>=(4 if condition else 2) else 0
    internal=names.get(key>>8,'') if key else '';args=[]
    for _ in range(r.unpack('I')):
        start=r.pos;typ=r.unpack('I')
        if typ==16:value={'type':typ,'position':r.unpack('fff')}
        else:
            integer=r.unpack('i');real=r.unpack('f');text=r.string()
            value={'type':typ,'integer':integer,'real':real,'text':text}
        value['start']=start;value['end']=r.pos;args.append(value)
    enabled=r.unpack('I') if version>=(5 if condition else 3) else 1
    if condition and version>=5:r.pos+=4
    assert r.pos==len(body),(internal,version,r.pos,len(body))
    return kind,internal,args,enabled

def walk(data,names,path=(),owner=-1):
    r=Reader(data);rows=[];list_index=0
    while r.pos<len(data):
        start=r.pos;idx,version,length=r.unpack('IHI');body=data[r.pos:r.pos+length];r.pos+=length
        assert len(body)==length;kind=names[idx];z=Reader(body);label=None;children=None
        if kind=='ScriptList':children=0;owner=list_index;list_index+=1
        elif kind=='ScriptGroup':label=z.string();z.pos+=2;children=z.pos
        elif kind=='Script':
            label=z.string();[z.string() for _ in range(3)];z.pos+=6
            if version>=2:z.pos+=4
            if version==5:z.pos+=5
            if version>=3:z.pos+=7;z.string()
            if version>=4:z.string()
            if version>=6:z.pos+=6
            children=z.pos
        elif kind=='OrCondition':children=0
        row={'kind':kind,'version':version,'start':start,'end':r.pos,'body':body,'path':path,'owner':owner,'index':idx}
        if label is not None:row['label']=label
        if kind in ['ScriptAction','ScriptActionFalse']:
            typ,internal,args,enabled=arguments(body,version,names)
            row.update(action_type=typ,action=internal,args=args,enabled=enabled)
        if children is not None:
            row['children_offset']=children;row['children']=walk(body[children:],names,path+((label,) if label is not None else ()),owner)
        rows.append(row)
    return rows

def actions(rows):
    for row in rows:
        if row['kind'] in ['ScriptAction','ScriptActionFalse']:yield row
        yield from actions(row.get('children',[]))

def hash_name(s):
    """SAGE SuperFastHash, matching the local compiler's StringHasher.cs."""
    b=s.encode('utf-8');v=len(b);u=lambda n:n&0xffffffff
    if not b:return 0
    for p in range(0,len(b)//4*4,4):
        v=u(v+int.from_bytes(b[p:p+2],'little'));v=u(v^u((int.from_bytes(b[p+2:p+4],'little')^u(v<<5))<<11));v=u(v+(v>>11))
    tail=b[len(b)//4*4:]
    if len(tail)==1:v=u(v+tail[0]);v=u((v<<10)^v);v=u(v+(v>>1))
    if len(tail)==2:v=u(v+int.from_bytes(tail,'little'));v=u(v^(v<<11));v=u(v+(v>>17))
    if len(tail)==3:v=u(v+int.from_bytes(tail[:2],'little'));v=u(v^u((v^(tail[2]<<2))<<16));v=u(v+(v>>11))
    v=u(v^(v<<3));v=u(v+(v>>5));v=u(v^(v<<2));v=u(v+(v>>15));return u(v^(v<<10))
