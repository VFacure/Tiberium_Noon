"""Check visible normal-roster and generated power labels and portrait identities."""
from pathlib import Path
import sys,json,xml.etree.ElementTree as E,collections
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build';N='{uri:ea.com:eala:asset}'
from build_kw_localization import parse_csf
from manifest import read_manifest
_,labels=parse_csf((B/'candidate/cnc3.csf').read_bytes());text={k.lower() for k,v in labels}
ix=json.loads((B/'inputs/tw-golden-index.json').read_text());cv=json.loads((B/'reports/source-conversion-map.json').read_text())
roster=json.loads((B/'reports/strategic-roster-inventory.json').read_text())['units']
image_names=set()
for p in [B/'candidate/data/static_mod.manifest',*sorted((B/'reference/KW').glob('*.manifest'))]:
    for a in read_manifest(p)[1]:
        if a['name'].startswith(('PackedTextureImage:','OnDemandTextureImage:','Texture:','OnDemandTexture:')):image_names.add(a['name'].split(':',1)[1].lower())
missing_text=[];missing_images=[];checked=[]
def check(e,source):
    for label,value in list(e.attrib.items())+[(c.tag.split('}')[-1],c.text or '') for c in e if len(c)==0]:
        if label in ['DisplayName','Description','TypeDescription','Title','Text','DescriptionLabel'] and ':' in value and value.lower() not in text:missing_text.append({'asset':source,'field':label,'key':value})
        if label in ['ButtonImage','SelectPortrait'] and value and value.lower() not in image_names:missing_images.append({'asset':source,'field':label,'image':value})
for r in roster:
    k='GameObject:'+r['unit'];rel=ix[k]['file'];e=next(e for e in E.parse(B/cv.get(rel,rel)).getroot() if e.get('id')==r['unit']);check(e,k);checked.append(k)
for file in ['ButtonTemplates.xml','StrategicRecruitment.xml']:
    root=E.parse(B/'source/kw-generated'/file).getroot()
    for e in root.iter():check(e,file+':'+str(e.get('id',e.tag.split('}')[-1])))
report={'normal_roster_objects_checked':len(checked),'native_or_addon_image_identities':len(image_names),'merged_text_labels':len(text),'missing_text':missing_text,'missing_images':missing_images,'passed':not missing_text and not missing_images,'live_visual_check_performed':False}
(B/'reports/presentation-validation.json').write_text(json.dumps(report,indent=2));print('Presentation references:',len(checked),'normal units;',len(missing_text),'missing labels;',len(missing_images),'missing images');print(json.dumps(missing_text[:10]+missing_images[:10],indent=2))
