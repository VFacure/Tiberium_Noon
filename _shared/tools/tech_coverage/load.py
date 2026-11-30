"""Tech coverage loader: merge an edition's gameplay assets into one dict {(type, id): (element, source)}.

TW: the decompiled Firestorm 1.12 base (TW/_Build/decompiled/base112.zip) overlaid by TW/_Build/source/assets.
KW: recovered-native < kw-converted < kw-generated < source/assets. What KW keeps only in compiled inputs
(weapons, upgrades, most command sets) is taken from TW by analyze.py (KW/docs/PARITY_AUDIT.md: the streams match)."""
import os, re, sys, zipfile, json, glob
import xml.etree.ElementTree as ET

TYPES = {"GameObject", "WeaponTemplate", "UpgradeTemplate", "LogicCommand", "LogicCommandSet",
         "ObjectCreationList", "SpecialPowerTemplate", "AttributeModifier", "PlayerTemplate"}
NS = "{uri:ea.com:eala:asset}"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def split_assets(text):
    """Yield (type, id, element) for each top-level asset in an AssetDeclaration."""
    try:
        root = ET.fromstring(text.encode("utf-8") if isinstance(text, str) else text)
    except ET.ParseError:
        return
    for el in root:
        t = el.tag.replace(NS, "")
        if t in TYPES and el.get("id"):
            yield t, el.get("id"), el


def add_file(db, data, src):
    for t, i, el in split_assets(data):
        db[(t, i)] = (el, src)


def load_tw():
    db = {}
    z = zipfile.ZipFile(os.path.join(ROOT, r"TW\_Build\decompiled\base112.zip"))
    for n in z.namelist():
        if n.split("/")[0] in TYPES and n.endswith(".xml"):
            add_file(db, z.read(n), "base112:" + n)
    for p in glob.glob(os.path.join(ROOT, r"TW\_Build\source\assets\*.xml")):
        if os.path.basename(p).split("_")[0] in TYPES:
            add_file(db, open(p, "rb").read(), "tw-source:" + os.path.basename(p))
    return db


def load_kw():
    db = {}
    rn = os.path.join(ROOT, r"KW\_Build\recovered-native")
    for t in TYPES:
        for p in glob.glob(os.path.join(rn, t, "*.xml")):
            add_file(db, open(p, "rb").read(), "kw-native:" + os.path.basename(p))
    for p in glob.glob(os.path.join(ROOT, r"KW\_Build\stock-recovered\GameObject\*.xml")):
        add_file(db, open(p, "rb").read(), "kw-stockrec:" + os.path.basename(p))
    for p in glob.glob(os.path.join(ROOT, r"KW\_Build\source\kw-converted\*.xml")):
        add_file(db, open(p, "rb").read(), "kw-converted:" + os.path.basename(p))
    for p in glob.glob(os.path.join(ROOT, r"KW\_Build\source\kw-generated\*.xml")):
        add_file(db, open(p, "rb").read(), "kw-generated:" + os.path.basename(p))
    for p in glob.glob(os.path.join(ROOT, r"KW\_Build\source\assets\*.xml")):
        if os.path.basename(p).split("_")[0] in TYPES:
            add_file(db, open(p, "rb").read(), "kw-source:" + os.path.basename(p))
    return db


if __name__ == "__main__":
    import collections
    for name, f in (("TW", load_tw), ("KW", load_kw)):
        db = f()
        print(name, collections.Counter(t for t, _ in db))
