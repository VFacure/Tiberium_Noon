"""Merge accepted Firestorm labels into native KW CSF without dropping base text."""
from pathlib import Path
import sys,json,struct,re,hashlib
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build'
def parse_csf(raw):
 header=struct.unpack_from('<6I',raw);assert raw[:4]==b' FSC';p=24;labels=[];total=0
 def uint():
  nonlocal p
  n=struct.unpack_from('<I',raw,p)[0];p+=4;return n
 for _ in range(header[2]):
  assert raw[p:p+4]==b' LBL';p+=4;count=uint();n=uint();label=raw[p:p+n].decode('cp1252');p+=n;values=[]
  for _ in range(count):
   tag=raw[p:p+4];p+=4;assert tag in [b' RTS',b'WRTS'],tag;n=uint();data=raw[p:p+n*2];assert len(data)==n*2;p+=n*2;text=bytes(x^255 for x in data).decode('utf-16-le');extra=b''
   if tag==b'WRTS':n=uint();extra=raw[p:p+n];p+=n
   values.append((tag,text,extra));total+=1
  labels.append((label,values))
 assert p==len(raw) and total==header[3],(p,len(raw),total,header)
 return header,labels
def write_csf(header,labels):
 h=list(header);h[2]=len(labels);h[3]=sum(len(v) for k,v in labels);out=bytearray(struct.pack('<6I',*h))
 for label,values in labels:
  name=label.encode('cp1252');out+=b' LBL'+struct.pack('<II',len(values),len(name))+name
  for tag,text,extra in values:
   raw=text.encode('utf-16-le');out+=tag+struct.pack('<I',len(raw)//2)+bytes(x^255 for x in raw)
   if tag==b'WRTS':out+=struct.pack('<I',len(extra))+extra
 return bytes(out)
if __name__=='__main__':
 base=(B/'inputs/kw-sidecars/cnc3.csf').read_bytes();header,labels=parse_csf(base);assert write_csf(header,labels)==base,'Native CSF round trip differs'
 raw=(B/'inputs/tw-final-r6-localization.str').read_bytes()
 try:text=raw.decode('utf-8-sig')
 except UnicodeDecodeError:text=raw.decode('cp1252')
 text=re.sub(r'(?m)^\s*//[^\r\n]*','',text)
 matches=list(re.finditer(r'(?ims)^\s*([A-Za-z0-9_:.-]+)\s*\n\s*"(.*?)"\s*\n\s*END\b',text));custom={m[1].lower():(m[1],m[2]) for m in matches}
 declared={m[1].lower() for m in re.finditer(r'(?m)^\s*([A-Za-z0-9_.-]+:[A-Za-z0-9_:.-]+)\s*$',text)};assert declared<=set(custom),('Unparsed STR labels',sorted(declared-set(custom)))
 combined={label.lower():(label,values) for label,values in labels};skipped=[];overridden=[];added=[]
 for key,(label,value) in custom.items():
  if key.startswith('gui:') and re.search(r'mainmenu|frontend|creditsscreen|versionstring|modversion',key):skipped.append(label);continue
  # STR uses escaped newlines in authored strings; CSF stores actual characters.
  value=value.replace('\\n','\n').replace('\\"','"')
  if key in combined:overridden.append(label)
  else:added.append(label)
  combined[key]=(label,[(b' RTS',value,b'')])
 balanced=[]  # C-35: reviewed balance text (balance-strings.json), one asserted substring per label.
 for label,r in json.loads((F/'balance-strings.json').read_text(encoding='utf-8'))['replace'].items():
  old_label,values=combined[label.lower()];assert len(values)==1 and values[0][1].count(r['old'])==1,(label,values)
  combined[label.lower()]=(old_label,[(values[0][0],values[0][1].replace(r['old'],r['new']),values[0][2])]);balanced.append(label)
 teched=[]  # C-36: KW port of the TW 0.1.4 tech-text fixes (tech-strings-c36.json, from tools/author_tech_text_c36.py), whole label asserted.
 tp=F/'tech-strings-c36.json'
 for label,r in (json.loads(tp.read_text(encoding='utf-8'))['set'].items() if tp.exists() else []):
  old_label,values=combined[label.lower()];assert len(values)==1 and values[0][1]==r['before'],('C-36 tech text baseline changed',label)
  combined[label.lower()]=(old_label,[(values[0][0],r['after'],values[0][2])]);teched.append(label)
 teched37=[]  # C-37: tech coverage, Air Supremacy and Jump Jet texts (tech-strings-c37.json, from tools/author_c37.py), whole label asserted.
 tp=F/'tech-strings-c37.json'
 for label,r in (json.loads(tp.read_text(encoding='utf-8'))['set'].items() if tp.exists() else []):
  old_label,values=combined[label.lower()];assert len(values)==1 and values[0][1]==r['before'],('C-37 tech text baseline changed',label)
  combined[label.lower()]=(old_label,[(values[0][0],r['after'],values[0][2])]);teched37.append(label)
 teched32=[]  # M-32: localisation sweep of the tech texts (tech-strings-m32.json, from tools/author_m32.py), whole label asserted, after C-37.
 tp=F/'tech-strings-m32.json'
 for label,r in (json.loads(tp.read_text(encoding='utf-8'))['set'].items() if tp.exists() else []):
  old_label,values=combined[label.lower()];assert len(values)==1 and values[0][1]==r['before'],('M-32 tech text baseline changed',label)
  combined[label.lower()]=(old_label,[(values[0][0],r['after'],values[0][2])]);teched32.append(label)
 teched43=[]  # C-43: Produces lists, Scrin requisition, support-power-only units (tech-strings-c43.json, from tools/author_c43.py), whole label asserted, after M-32.
 tp=F/'tech-strings-c43.json'
 for label,r in (json.loads(tp.read_text(encoding='utf-8'))['set'].items() if tp.exists() else []):
  old_label,values=combined[label.lower()];assert len(values)==1 and values[0][1]==r['before'],('C-43 text baseline changed',label)
  combined[label.lower()]=(old_label,[(values[0][0],r['after'],values[0][2])]);teched43.append(label)
 fallbacks=[]
 for label,value in json.loads((F/'localization-fallbacks.json').read_text(encoding='utf-8')).items():
  if label.lower() not in combined:
   combined[label.lower()]=(label,[(b' RTS',value,b'')]);fallbacks.append(label)
 branded=[]  # Tiberium Noon branding: visible mod-identity strings (branding.json), applied last.
 for label,value in json.loads((F/'branding.json').read_text(encoding='utf-8'))['strings'].items():
  old=combined.get(label.lower(),(label,[]))[0];combined[label.lower()]=(old,[(b' RTS',value,b'')]);branded.append(label)
 output=write_csf(header,list(combined.values()));check=parse_csf(output);assert len(check[1])==len(combined)
 target=B/'candidate/cnc3.csf';target.write_bytes(output)
 report={'native_kw_labels':len(labels),'accepted_firestorm_labels':len(custom),'overridden_kw_labels':overridden,'added_labels':added,'skipped_front_end_labels':skipped,'final_labels':len(combined),'stock_csf_exact_roundtrip':True,'stock_labels_not_dropped':True,'file':str(target.relative_to(B/'candidate')),'bytes':len(output),'sha256':hashlib.sha256(output).hexdigest(),'source':'Accepted TW revision 6 localization, independently copied; native KW base CSF from effective 1.2 loader chain.'}
 report['balance_labels']=balanced;report['tech_text_c36_labels']=teched;report['tech_text_c37_labels']=teched37;report["tech_text_m32_labels"]=teched32;report["tech_text_c43_labels"]=teched43; report['missing_source_labels_filled']=fallbacks;report['branding_labels']=branded
 (B/'reports/kw-localization-validation.json').write_text(json.dumps(report,indent=2));print('KW localization labels',len(combined),'base',len(labels),'Firestorm',len(custom),'front-end exclusions',len(skipped),'fallback labels',len(fallbacks))
