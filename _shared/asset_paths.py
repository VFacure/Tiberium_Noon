"""The one place that says where the shared asset library is (both editions).

ASSETS_ROOT is the environment variable TIBERIUM_NOON_ASSETS when set, else <repo root>/_assets.
Every tool of either edition that reads an external (third-party, unpacked) file reads it through these names.
TIBERIUM_NOON_RESONANCE points the Resonance slug at another copy (for example the original unpacked folder),
which is how a build from the original is compared with a build from the clone.
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PROJECTS = REPO.parent
ASSETS_ROOT = Path(os.environ.get('TIBERIUM_NOON_ASSETS') or REPO / '_assets')
MANIFESTS = ASSETS_ROOT / 'MANIFEST'

FIRESTORM_UNPACKED = ASSETS_ROOT / 'firestorm-unpacked'           # clone of the Firestorm Unpacked recovery
RESONANCE_UNPACKED = Path(os.environ.get('TIBERIUM_NOON_RESONANCE') or ASSETS_ROOT / 'resonance-unpacked')
RESONANCE_UNPACK = RESONANCE_UNPACKED / 'Unpack'                  # clone of the Tiberium Resonance recovery
KW_MODSDK = ASSETS_ROOT / 'kw-modsdk-2020'                        # two files of EA's Kane's Wrath Mod SDK

STABLE_GAMEPLAY = FIRESTORM_UNPACKED / 'source' / 'streams' / 'StableGameplay'
STOCK_TW_MANIFESTS = RESONANCE_UNPACK / 'references' / 'TW'
MANIFEST_READER = RESONANCE_UNPACK / 'tools'
SDK_XML = KW_MODSDK / '_CnC3_SDK' / 'CnC3Xml'


def resonance(rel):
    """A path inside the cloned 'Tiberium Resonance Unpacked' folder."""
    return RESONANCE_UNPACKED / rel
