"""Helpers shared by author_c48.py (the same definitions as in author_c46.py: span, obj_path, variants, module)."""
from pathlib import Path
import sys, re
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import resolve
import c46_sides as C


def span(s, tag, oid):
    m = re.search(r'<%s id="%s"[\s>/]' % (tag, re.escape(oid)), s); assert m, (tag, oid)
    end = s.index('</%s>' % tag, m.start()) + len('</%s>' % tag); return m.start(), end


def obj_path(oid):
    p = resolve('GameObject:' + oid); assert p is not None and p.exists(), ('no source for', oid)
    assert 'tw-golden' not in str(p), ('frozen golden file', oid, p)
    return p


def variants(uid):
    out = [uid]
    for v in ('Veteran', 'Elite', 'Heroic'):
        p = resolve('GameObject:%s_%s' % (uid, v))
        if p is not None and p.exists(): out.append('%s_%s' % (uid, v))
    return out


def module(side, uid):
    d = C.SIDES[side]
    trig = ['<TriggeredBy>%s</TriggeredBy>' % C.upgrade_id(side)]
    if d['marker']: trig.append('<TriggeredBy>%s</TriggeredBy>' % d['marker'])
    trig += ['<ConflictsWith>%s</ConflictsWith>' % c for c in d['conflicts']]
    return ('      <AttributeModifierUpgrade id="ModuleTag_C46_%s" RequiresAllTriggers="%s" RequiresAllConflictingTriggers="False" Permanent="False" '
            'WaypointMode="False" WaypointModeTerminal="True" AttributeModifier="%s">\n%s\n      </AttributeModifierUpgrade>\n') % (
        side, 'True' if d['marker'] else 'False', C.modifier_id(side), '\n'.join('        ' + t for t in trig))
