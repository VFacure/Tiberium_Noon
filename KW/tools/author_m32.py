"""M-32 (KW): the localisation sweep applied to the KW tech and upgrade texts -> tech-strings-m32.json.

    python tools/author_m32.py

Texts come from two places, both read-only inputs:
  * _shared/docs/localisation_sweep_KW.json (M-31): whole-label before/after for the KW labels, asserted against the live candidate CSF;
  * TW/_Build/reports/author-m32-070.json (the TW overrides that carry the owner's decisions of 2026-11-20): each TW override is
    reduced to the fragment it changes (common prefix and suffix removed) and applied to the KW live text, so KW wording that differs
    from TW (for example 'begin research') is kept. The fragment must occur exactly once in the KW text.
KW-only decisions: the Disruption Tower is removed from the Disruption Modules texts (decision 6, text only).
build_kw_localization.py applies the result after the C-37 block and asserts each label's before text.
"""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; R = F.parent
sys.path.insert(0, str(F / 'tools'))
from build_kw_localization import parse_csf

# Disruption Modules (decision 6): remove the tower, keep everything else of the sweep text
DM = {
    'UpgradeDesc:NODDisruptionModules': ('Affects Nod vehicles and structures: Disruption Tower, Phantom, Stealthed Harvester, Terror Drone.', 'Affects Nod vehicles: Phantom, Stealthed Harvester, Terror Drone.'),
}
DM_TOOLTIP = ('Disruption Towers, Phantoms, Stealthed Harvesters, and Terror Drones', 'Phantoms, Terror Drones, and Stealthed Harvesters (Nod vehicles)')


def frag(old, new):
    i = 0
    while i < min(len(old), len(new)) and old[i] == new[i]: i += 1
    j = 0
    while j < min(len(old), len(new)) - i and old[-1 - j] == new[-1 - j]: j += 1
    return old[i:len(old) - j], new[i:len(new) - j], i, j


def main(csf=None):
    h, labels = parse_csf((csf or F / '_Build/candidate/cnc3.csf').read_bytes())
    live = {l.lower(): (l, v[0][1]) for l, v in labels}
    sweep = json.loads((R / '_shared/docs/localisation_sweep_KW.json').read_text(encoding='utf-8'))['set']
    tw = {c['label']: c for c in json.loads((R / 'TW/_Build/reports/author-m32-070.json').read_text(encoding='utf-8'))['changes']}
    out, notes = {}, []
    for k, c in tw.items():
        if k.lower() not in live:
            notes.append((k, 'label not in KW')); continue
        lab, txt = live[k.lower()]
        o, n = c['old'].replace('\\n', '\n'), c['new'].replace('\\n', '\n')
        fo, fn, i, j = frag(o, n)
        if fo == '' and txt.count(o[:i]) >= 1 and (i == len(o)) :
            # pure insertion after the common prefix: anchor on the prefix' last line end (append at its end when the prefix is the whole old text)
            new_txt = txt + fn if txt == o else None
        else:
            new_txt = txt.replace(fo, fn, 1) if txt.count(fo) == 1 else None
        if new_txt is None:
            # KW text differs around the insertion: anchor on the whole first line of the old text
            first = o.split('\n')[0]
            new_first = n.split('\n')[0]
            if first in txt and first == o and txt.count(first) == 1 and n.startswith(first):
                new_txt = txt.replace(first, n.split('\n\n')[0] if '\n\n' in n and '\n\n' not in o else n, 1) if txt == first else None
        if new_txt is None and txt == o:
            new_txt = n  # KW text equals the TW text: take the TW text whole
        if new_txt is None:
            notes.append((k, 'KW text differs; handled by the sweep or by hand')); continue
        out[lab] = dict(before=txt, after=new_txt)
    for k, v in sweep.items():
        if k in out or k.lower() not in live: continue
        lab, txt = live[k.lower()]
        assert txt == v['before'], ('KW live text differs from the sweep baseline', k)
        out[lab] = dict(before=txt, after=v['after'])
    # decision 6
    for k, (a, b) in DM.items():
        lab, txt = live[k.lower()]; assert txt == sweep[k]['before']
        out[lab]['after'] = out[lab]['after'].replace(a, b)
    lab, txt = live['desc:noddisruptionmodules']
    a = out[lab]['after'] if lab in out else txt
    a = re.sub(r'all Disruption Towers, Phantoms, Stealthed Harvesters, and Terror Drones( \(Nod vehicles and structures\))?', 'all Phantoms, Terror Drones, and Stealthed Harvesters (Nod vehicles)', a)
    out[lab] = dict(before=txt, after=a)
    # KW-only findings (reports/tech-audit-m32.json, run on the C-38 source)
    # Battle Drones: the audit finds no object triggered directly, but the repair drones the Engineer, MRT, Orca Battle Fortress and the
    # production structures spawn carry the gun (render_GameObject_GDI*RepairDrone.xml), so the TW text applies unchanged.
    def sub(k, a, b):
        lab = live[k.lower()][0]; assert a in out[lab]['after'], (k, a); out[lab]['after'] = out[lab]['after'].replace(a, b)
    # Blink Packs: KW also lets the Conqueror Battleship blink (SpecialPower_UseEradicatorBlinkPack)
    sub('UpgradeDesc:AlienBlinkPack', 'Affects Scrin infantry and vehicles: Shock Trooper, Mastermind, Eradicator Hexapod, Explorer, Reaver.', 'Affects Scrin infantry, vehicles and aircraft: Shock Trooper, Mastermind, Eradicator Hexapod, Explorer, Reaver, Conqueror Battleship.')
    sub('Desc:UpgradeBlinkPack', 'Explorers and Reavers (Scrin infantry and vehicles)', 'Explorers, Reavers and the Conqueror Battleship (Scrin infantry, vehicles and aircraft)')
    # EMP Retrofitting: the KW audit also finds the Cyborg Decimator
    sub('UpgradeDesc:NODEMPBurst', 'Cyborg Commando, Cyborg Pummeler, Raider Buggy.', 'Cyborg Commando, Cyborg Decimator, Cyborg Pummeler, Raider Buggy.')
    sub('Desc:UpgradeEmpBurst', 'Cyborg Pummelers, and the Cyborg Commando (Nod infantry and vehicles)', 'Cyborg Pummelers, Cyborg Decimators and the Cyborg Commando (Nod infantry and vehicles)')
    for lab, v in out.items(): assert v['before'] != v['after'], lab
    doc = {'purpose': 'M-32: localisation sweep, whole-label before/after (tools/author_m32.py). build_kw_localization.py asserts each label\'s before text and sets the after text.', 'set': dict(sorted(out.items())), 'not_applied': notes}
    (F / 'tech-strings-m32.json').write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding='utf-8')
    print(len(out), 'labels;', len(notes), 'not applied')
    for n in notes: print('  NOTE', n)


if __name__ == '__main__':
    main()
