"""Merge compiled KW behavior modules while retaining mission-only modules.

The KW GameObject behavior root is at 476, independently verified by the working
KW free-crawler host injector. All copied import/relocation offsets are rebased.
"""
import copy,struct,zlib
U=lambda b,p:struct.unpack_from('<I',b,p)[0]
def offsets(a,kind):
    values=list(struct.unpack('<'+'I'*(len(a[kind])//4),a[kind]))
    assert values.pop()==0xffffffff
    assert all(p%4==0 and p+4<=len(a['bin']) for p in values)
    return values
def modules(a):
    assert a['type_hash']=='50612de9',(a['name'],a['type_hash'])
    b=a['bin'];h=U(b,476)
    if not h:return []
    n,p=struct.unpack_from('<II',b,h);assert p+4*n<=len(b)
    return [U(b,p+4*i) for i in range(n)]
def identity(a,p):
    b=a['bin'];tag=U(b,p)
    # SpecialPowerManager: compare the actual power, not decompiler module IDs.
    if tag==771889415:return (tag,tuple(a['references'][U(b,p+8)]))
    return (tag,U(b,p+4))
def merge_behaviors(original,donor,selected=None):
    assert original['type_hash']==donor['type_hash']=='50612de9'
    a=copy.deepcopy(original);b=bytearray(a['bin']);old=bytes(b)
    src=modules(donor)
    if selected is not None:src=[p for p in src if selected(donor,p)]
    if not src:return a,{'added':0,'replaced':0}
    ptrs=modules(a);by={identity(a,p):i for i,p in enumerate(ptrs)}
    assert len(by)==len(ptrs),(a['name'],'duplicate native behavior identity')
    imp=offsets(a,'imp');relo=offsets(a,'relo')
    while len(b)%4:b.append(0)
    shift=len(b);refshift=len(a['references']);b.extend(donor['bin'])
    for p in offsets(donor,'relo'):
        v=U(b,shift+p)
        if v:struct.pack_into('<I',b,shift+p,v+shift)
        relo.append(shift+p)
    for p in offsets(donor,'imp'):
        v=U(b,shift+p);assert v<len(donor['references'])
        struct.pack_into('<I',b,shift+p,v+refshift);imp.append(shift+p)
    a['references'].extend(donor['references']);added=replaced=0
    for p in src:
        k=identity(donor,p)
        if k in by:ptrs[by[k]]=shift+p;replaced+=1
        else:by[k]=len(ptrs);ptrs.append(shift+p);added+=1
    head=len(b);b.extend(struct.pack('<II',len(ptrs),head+8));relo.append(head+4)
    for p in ptrs:relo.append(len(b));b.extend(struct.pack('<I',p))
    struct.pack_into('<I',b,476,head)
    assert b[:476]==old[:476] and b[480:len(old)]==old[480:]
    a['bin']=bytes(b)
    for kind,values in [('imp',imp),('relo',relo)]:a[kind]=struct.pack('<'+'I'*(len(set(values))+1),*sorted(set(values)),0xffffffff)
    a['instance_hash']=f'{zlib.crc32(b):08x}'
    assert len(modules(a))==len(ptrs)
    for p in offsets(a,'imp'):assert U(b,p)<len(a['references'])
    for p in offsets(a,'relo'):assert U(b,p)<len(b)
    return a,{'added':added,'replaced':replaced,'original_bytes_preserved_except_behavior_pointer':True}
