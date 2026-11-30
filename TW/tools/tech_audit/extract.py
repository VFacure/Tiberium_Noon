import os,re,json,sys,glob
import xml.etree.ElementTree as ET
X=sys.argv[1]; NS='{uri:ea.com:eala:asset}'
def root(p):
    r=ET.parse(p).getroot(); return r[0]
def strip(t): return t.replace(NS,'')
up={}
for p in glob.glob(X+'/UpgradeTemplate/*.xml'):
    e=root(p); up[e.get('id')]={k:e.get(k) for k in ('DisplayName','Description','TypeDescription','Type','BuildCost','BuildTime','IconImage')}
cmds={}
for p in glob.glob(X+'/LogicCommand/*.xml'):
    e=root(p); d={'Type':e.get('Type')}
    for c in e:
        d.setdefault(strip(c.tag),[]).append(c.text)
    cmds[e.get('id')]=d
sets={}
for p in glob.glob(X+'/LogicCommandSet/*.xml'):
    e=root(p); sets[e.get('id')]=[c.text for c in e if strip(c.tag)=='Cmd']
objs={}
for p in glob.glob(X+'/GameObject/*.xml'):
    e=root(p); oid=e.get('id')
    side=e.get('Side'); kind=e.get('KindOf') or ''
    disp=[c.text for c in e if strip(c.tag)=='DisplayUpgrade']
    trig={}
    for b in e.iter():
        t=strip(b.tag)
        for c in b:
            ct=strip(c.tag)
            if ct in ('TriggeredBy','RequiresUpgrade','ConflictsWith','RemovesUpgrades','RequiredUpgrade') and c.text:
                trig.setdefault(c.text,set()).add(t+('' if ct=='TriggeredBy' else '/'+ct))
        for a in ('UpgradeToGrant','RequiredUpgrade','Upgrade','UpgradeRequired'):
            pass
    wsets=[]
    for b in e.iter():
        if strip(b.tag)=='WeaponSetUpgrade' or strip(b.tag)=='WeaponSet':
            pass
    objs[oid]={'side':side,'kind':kind,'desc':e.get('Description'),'type':e.get('TypeDescription'),'cs':e.get('CommandSet'),'disp':disp,'trig':{k:sorted(v) for k,v in trig.items()},'cost':e.get('BuildCost'),'editor':e.get('EditorName'),'btn':e.get('ButtonImage')}
json.dump({'up':up,'cmds':cmds,'sets':sets,'objs':objs},open(sys.argv[2],'w'),indent=0)
print(len(up),len(cmds),len(sets),len(objs))
