#!/usr/bin/env python
"""Step 2 curation of the GDI and neutral (TW port) descriptions.

Reads audit.csv / drafts.json (written by gen_descriptions.py), applies the mechanical clean-up of the
standard, applies the hand decisions in curation_gdi_neutral_fixes.py and writes
overrides/gdi.json and overrides/neutral.json.  Re-run:  python curate_gdi_neutral.py
"""
import sys, os, re, csv, json, collections
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curation_gdi_neutral_fixes as F

D = os.path.abspath(os.path.join(HERE, '..'))
NB = ' '
BUL = NB * 5 + '» '
NL = '\\n'
TYPE_EXTRA = ['Crate', 'Tech Structure', 'Tiberium Crystal', 'Support Power', 'Utility Aircraft']  # step 2 additions

# research / provider buildings in tech order (the Disruptor and the Rifleman examples follow it)
TIER = ['Command Post', 'Tank Armory', 'Airfield', 'Tech Center', 'Advanced Battle Lab', 'Space Command Uplink']


def tier(where):
    first = where.split(',')[0].strip()
    return TIER.index(first) if first in TIER else len(TIER)


def sort_upg(items):
    return sorted(items, key=lambda t: (tier(t[1]), t[1], t[0]))


def num(s):
    return s


def bullets(items):
    return NL.join(BUL + (f'{n} ({w})' if w else n) for n, w in items) if items else BUL + 'None'


def fit_unit(abil, upg, limit=12):
    """at most `limit` bullet lines in Abilities + Upgrades together (16 lines in all); excess becomes 'and N more'."""
    abil = list(abil); upg = list(upg)

    def cnt(a, u): return max(len(a), 1) + max(len(u), 1)
    while cnt(abil, upg) > limit:
        tgt = upg if len(upg) >= len(abil) else abil
        if tgt is upg and len(upg) <= 1 and len(abil) > 1: tgt = abil
        # drop the last real entry, keep or extend the 'and N more' marker
        if tgt and tgt[-1][0].startswith('and ') and tgt[-1][0].endswith(' more'):
            n = int(tgt[-1][0].split()[1]); tgt.pop(); tgt.pop() if tgt else None
            tgt.append((f'and {n + 2} more', ''))
        else:
            tgt.pop(); tgt.append((f'and 2 more', ''))
    return abil, upg


def mk_unit(typ, dmg, strong, abil, upg):
    t = f"{typ}. Damage Type: {', '.join(dmg) if dmg else 'None'}{NL}Strong vs. {', '.join(strong) if strong else 'None'}."
    abil, upg = fit_unit(abil, upg)
    d = f"Abilities:{NL}{bullets(abil)}{NL}Upgrades:{NL}{bullets(upg)}"
    return t, d


def lst(items, cap=8):
    if not items: return BUL + 'None'
    shown = [BUL + i for i in items[:cap]]
    if len(items) > cap: shown.append(BUL + f'and {len(items) - cap} more')
    return NL.join(shown)


def mk_struct(typ, dmg, strong, built, power, req, prod, res, unl, abil, upg):
    one = lambda items: ', '.join(items) if items else 'None'
    t = f"{typ}. Damage Type: {', '.join(dmg) if dmg else 'None'}{NL}Strong vs. {', '.join(strong) if strong else 'None'}."
    d = (f"Built at: {one(built)}{NL}Power: {power}{NL}Requires: {one(req)}{NL}Produces:{NL}{lst(prod)}{NL}Researches:{NL}{lst(res)}{NL}Unlocks:{NL}{lst(unl)}{NL}"
         f"Abilities:{NL}{bullets(abil)}{NL}Upgrades:{NL}{bullets(upg)}")
    return t, d
