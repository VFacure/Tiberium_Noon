"""Remove absent KW promotion OCL attributes instead of allocating empty refs.

Only independent KW compiler inputs are replaced; hardlinks, if any, are broken
before writing. Nonempty promotion OCLs and every gameplay value are preserved.
"""
from pathlib import Path
import xml.etree.ElementTree as E, json, hashlib, os, sys
F=Path(__file__).resolve().parents[1]; B=F/'_Build'
E.register_namespace('', 'uri:ea.com:eala:asset')
index=json.loads((B/'inputs/tw-golden-index.json').read_text())
conversion_path=B/'reports/source-conversion-map.json'; conversion=json.loads(conversion_path.read_text())
entry=B/'source/Static.xml'; includes=E.parse(entry).getroot()
changed=[]; replacements={}; baseline_verified=0
for key,record in sorted(index.items()):
 if not key.startswith('ExperienceLevelTemplate:'):continue
 p=B/record['file'];backup=B/'diagnostics/empty-levelup-ocl-baseline'/p.relative_to(B)
 original=backup.read_bytes() if backup.exists() else p.read_bytes()
 root=E.fromstring(original); targets=[e for e in root if e.tag.endswith('}ExperienceLevelTemplate') and e.get('LevelUpOCL')=='']
 if not targets:continue
 assert p.is_relative_to(B.resolve()),p
 target=B/'source/kw-converted'/('nullocl_'+p.name)
 if '--write' in sys.argv:
  backup.parent.mkdir(parents=True,exist_ok=True)
  if not backup.exists():backup.write_bytes(original)
  for e in targets:del e.attrib['LevelUpOCL']
  E.indent(root,space='  ')
  target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b'<?xml version="1.0"?>\r\n'+E.tostring(root,encoding='utf-8'))
  # Restore original golden input from the initial diagnostic migration, if needed.
  if p.read_bytes()!=original:
   tmp=p.with_suffix('.kw-null-fix.tmp');tmp.write_bytes(original);os.replace(tmp,p)
  assert p.read_bytes()==backup.read_bytes();baseline_verified+=1
  previous=B/conversion.get(record['file'],record['file'])
  replacements[previous.resolve()]=target
  conversion[record['file']]=target.relative_to(B).as_posix()
 changed.append(str(target))
report={'changed_existing_files':changed,'only_change':'Remove LevelUpOCL attribute when exactly empty; retain nonempty values','applied':'--write' in sys.argv,'runtime_accepted':False,'original_golden_inputs_byte_verified':baseline_verified}
if '--write' in sys.argv:
 for inc in includes.findall('./{*}Includes/{*}Include'):
  old=(entry.parent/inc.get('source')).resolve()
  if old in replacements:inc.set('source',os.path.relpath(replacements[old],entry.parent).replace('\\','/'))
 E.indent(includes,space='  ');entry.write_bytes(b'<?xml version="1.0"?>\r\n'+E.tostring(includes,encoding='utf-8'))
 conversion_path.write_text(json.dumps(conversion,indent=2))
 (F/'reports/empty-levelup-ocl-fix.json').write_text(json.dumps(report,indent=2))
print('Empty promotion OCL attributes:',len(changed),'files; applied:',report['applied'])
