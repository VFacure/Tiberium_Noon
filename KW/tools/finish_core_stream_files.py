"""Create the standard KW LOD alias and preserve generated string-hash streams."""
from pathlib import Path
import sys,json,struct,copy,shutil,hashlib
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build'
from stream_io import load,write,key
from manifest import read_manifest
report=json.loads((B/'reports/runtime-assembly-audit.json').read_text());build=report['build'];root=B/'candidate/data';p=root/'static_mod.manifest';h,assets=load(p)
alias=[dict(a,bin=b'',imp=b'',relo=b'') for a in assets];ap=root/'static_l_mod.manifest'
write(ap,alias,streamrefs=b'\x02static_mod.manifest\0\x01global.manifest\0\x01static.manifest\0',types_hash=313780067)
raw=bytearray(ap.read_bytes());struct.pack_into('<4I',raw,16,h['binary_bytes'],h['max_binary'],h['max_relo'],h['max_imp']);ap.write_bytes(raw)
for dst,src in [('static.version','Static.version'),('static_l.version','Static_l.version')]:shutil.copy2(B/build/src,root/dst)
for ext in ['manifest','bin','imp','relo']:shutil.copy2(B/build/('stringhashes.'+ext),root/('stringhashes.'+ext))
ah,aa=read_manifest(ap);assert len(aa)==len(assets) and all(not a['binary_bytes'] for a in aa)
assert [(a['name'],a['type_hash'],a['instance_hash']) for a in aa]==[(a['name'],a['type_hash'],a['instance_hash']) for a in assets]
assert (root/'static_l_mod.bin').stat().st_size==4
files=[{'file':str(f.relative_to(B/'candidate')),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in sorted(root.iterdir()) if f.is_file()]
(B/'reports/core-stream-file-validation.json').write_text(json.dumps({'build':build,'files':files,'lod_alias_assets':len(aa),'lod_payloads_reused_from_full_stream':True,'scratch_maxima_preserved':True,'runtime_mod_not_complete':True},indent=2));print('Validated core stream family and LOD alias',len(aa),'assets')
