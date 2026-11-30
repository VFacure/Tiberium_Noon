"""Read little-endian SAGE version 5 manifests without proprietary dependencies."""
import struct, pathlib

def read_manifest(path):
    b=pathlib.Path(path).read_bytes()
    endian,linked,ver=struct.unpack_from('<BBH',b)
    assert endian==0 and ver==5,(path,endian,ver)
    vals=struct.unpack_from('<11I',b,4)
    keys=['checksum','types_hash','asset_count','binary_bytes','max_binary','max_relo','max_imp','refs_bytes','stream_refs_bytes','names_bytes','sources_bytes']
    h=dict(zip(keys,vals));h.update(version=ver,linked=linked)
    refs_start=48+h['asset_count']*44
    sr_start=refs_start+h['refs_bytes'];names_start=sr_start+h['stream_refs_bytes'];sources_start=names_start+h['names_bytes']
    assert sources_start+h['sources_bytes']==len(b),(path,len(b),sources_start+h['sources_bytes'])
    def string(start,offset):
        end=b.index(0,start+offset)
        return b[start+offset:end].decode('utf-8',errors='replace')
    h['stream_references_raw']=b[sr_start:names_start].decode('utf-8',errors='replace')
    assets=[];bp=ip=rp=4
    for i in range(h['asset_count']):
        v=struct.unpack_from('<11I',b,48+i*44)
        typ,inst,th,ih,ro,rc,no,so,bs,rs,isz=v
        assert ro+rc*8<=h['refs_bytes']
        refs=[struct.unpack_from('<II',b,refs_start+ro+j*8) for j in range(rc)]
        assets.append(dict(index=i,name=string(names_start,no),source=string(sources_start,so),type_id=f'{typ:08x}',instance_id=f'{inst:08x}',type_hash=f'{th:08x}',instance_hash=f'{ih:08x}',binary_bytes=bs,relo_bytes=rs,imp_bytes=isz,binary_offset=bp,relo_offset=rp,imp_offset=ip,references=refs))
        bp+=bs;rp+=rs;ip+=isz
    h['expected_bin_bytes']=bp;h['expected_imp_bytes']=ip;h['expected_relo_bytes']=rp
    return h,assets
