"""Validate explicitly extended crawler skeletons without weakening donor pivot checks."""
import struct
EXTENDED={'GSX_CRAWLERC_SKL','NSX_CRAWLERC_SKL'}
PARK_NAMES=[f'RUNWAY{row}PARK{col}HAN' for row in range(2) for col in range(2)]
def pivots(raw):
 n,p=struct.unpack_from('<II',raw,4);out=[]
 for i in range(n):
  q=p+104*i;ln,ptr=struct.unpack_from('<II',raw,q);out.append((raw[ptr:ptr+ln].rstrip(b'\0').decode('utf-8'),raw[q+8:q+104]))
 return out

def verify_extension(original,built):
 old,new=pivots(original),pivots(built)
 assert len(new)==len(old)+4,(len(old),len(new))
 assert new[:len(old)]==old,'Original pivot identity, parent, rotation or transform changed'
 assert [x[0] for x in new[len(old):]]==PARK_NAMES
 for _,data in new[len(old):]:
  assert struct.unpack_from('<i',data)[0]==0
  assert all(abs(v)<10000 for v in struct.unpack_from('<3f',data,4))
 return len(old)
