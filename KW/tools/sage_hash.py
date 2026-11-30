"""SAGE StringHasher (SuperFastHash), with the SDK's explicit hexadecimal syntax."""
def hash_string(value):
 b=value.encode('utf-8');n=len(b);mask=0xffffffff
 if not n:return 0
 if len(b)==10 and b[:2]==b'0x':return int(value[2:],16)
 h=n;p=0
 for _ in range(n//4):
  h=(h+int.from_bytes(b[p:p+2],'little'))&mask
  h=(h^((int.from_bytes(b[p+2:p+4],'little')^(h<<5))<<11))&mask
  h=(h+(h>>11))&mask;p+=4
 r=n%4
 if r==1:
  h=(h+b[p])&mask;h=((h<<10)^h)&mask;h=(h+(h>>1))&mask
 elif r==2:
  h=(h+int.from_bytes(b[p:p+2],'little'))&mask;h=(h^(h<<11))&mask;h=(h+(h>>17))&mask
 elif r==3:
  h=(h+int.from_bytes(b[p:p+2],'little'))&mask;h=(h^((h^(b[p+2]<<2))<<16))&mask;h=(h+(h>>11))&mask
 h=(h^(h<<3))&mask;h=(h+(h>>5))&mask;h=(h^(h<<2))&mask;h=(h+(h>>15))&mask;h=(h^(h<<10))&mask
 return h
assert hash_string('GameObject')==0x942fff2d
assert hash_string('LogicCommand')==0x7d464170
assert hash_string('0x982aeb03')==0x982aeb03
