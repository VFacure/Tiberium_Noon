"""One-time, evidence-based addition of existing host production commands to crawler menus."""
from pathlib import Path
import pickle,json,xml.etree.ElementTree as E,shutil,copy
B=Path(__file__).resolve().parents[1];N='uri:ea.com:eala:asset';E.register_namespace('',N)
import sys; sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'_shared'))
from asset_paths import SDK_XML as SDK  # shared asset library (TIBERIUM_NOON_ASSETS)
def t(n):return '{'+N+'}'+n
def load_host():
 h={k:E.fromstring(v) for k,v in pickle.loads((B/'reports/firestorm-source.pkl').read_bytes()).items()}
 for e in E.parse(SDK/'GlobalData/LogicCommand.xml').getroot():
  if e.get('id'):h.setdefault(e.tag.split('}')[-1]+':'+e.get('id'),e)
 h['GameObject:NODDisruptionTower']=next(e for e in E.parse(SDK/'NOD/Structures/NODDisruptionTower.xml').getroot() if e.get('id')=='NODDisruptionTower')
 return h
