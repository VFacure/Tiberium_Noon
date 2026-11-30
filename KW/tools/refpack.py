"""Local RefPack decoder from the earlier recovery tooling."""
def prefix(b,limit):
 if len(b)<5 or b[1]!=251 or b[0] not in (16,144):return b[:limit]
 n=4 if b[0]&128 else 3;size=int.from_bytes(b[2:2+n],'big');p=2+n;out=bytearray();assert limit<=size
 while len(out)<limit:
  c=b[p];p+=1;run=off=0
  if c<128:d=b[p];p+=1;lit=c&3;run=((c&28)>>2)+3;off=((c&96)<<3)+d+1
  elif c<192:d,e=b[p:p+2];p+=2;lit=d>>6;run=(c&63)+4;off=((d&63)<<8)+e+1
  elif c<224:d,e,f=b[p:p+3];p+=3;lit=c&3;run=((c&12)<<6)+f+5;off=((c&16)<<12)+(d<<8)+e+1
  elif c<252:lit=((c&31)<<2)+4
  else:lit=c&3
  assert p+lit<=len(b);out.extend(b[p:p+lit]);p+=lit
  if run:
   assert off<=len(out);pattern=out[-off:];out.extend((pattern*((run+off-1)//off))[:run])
  assert len(out)<=size
  if c>=252:assert len(out)==size;break
 assert len(out)>=limit
 return bytes(out[:limit])
