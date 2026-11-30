"""C-40: reproduce the engine evidence for the KW AI's epic/heavy-unit bias (read-only; docs/AI_PERSONALITIES.md (b)).

    python tools/analyze_unit_builder_c40.py      ->  reports/c40-engine-analysis.json  (summary printed)

Reads the installed executables (never writes them): KW 1.2 RetailExe/1.2/cnc3ep1.dat and TW 1.9 RetailExe/1.9/cnc3game.dat
(override with TN_KW_EXE / TN_TW_EXE). Uses capstone + pefile (from ../Minimap_Rotator/tools/python_deps when not
installed) the same way CNC3-KW_Engine_Improvements/tools/port.py does: layout-dependent addresses are masked.

Facts it checks, each printed PASS/FAIL:
  unit_choice_tree  the unit chooser (KW 0x806c74 / TW 0x7db7da) and its callees, compared recursively: how many
                    functions are identical and which differ.
  sort_added        KW's two candidate-list builders end with a call to the sort (0x8051ff); TW's do not.
  sort_key          the sort's insertion step compares the record's first dword (unsigned, greater-first) and the list
                    builder fills it from the unit template's data dword +4 (the low KindOf bits).
  best_anchor       the Shape pick (KW 0x7f9208, identical in TW) handles BEST (0) by giving weight 1 to element 0.
  scorer_identical  the candidate scorer (KW 0x7f2d2d / TW 0x7c8c0e) is identical.
"""
import os, sys, struct, re, json, difflib, bisect
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; P = F.parents[1]
sys.path.insert(0, str(P / 'Minimap_Rotator' / 'tools' / 'python_deps'))
import pefile, capstone
from capstone import x86

KW = os.environ.get('TN_KW_EXE', r"D:/SteamLibrary/steamapps/common/Command and Conquer 3 - Kane's Wrath/RetailExe/1.2/cnc3ep1.dat")
TW = os.environ.get('TN_TW_EXE', r"D:/SteamLibrary/steamapps/common/Command and Conquer 3 Tiberium Wars/RetailExe/1.9/cnc3game.dat")


class Img:
    def __init__(self, path):
        pe = pefile.PE(path, fast_load=False); self.pe = pe; self.base = pe.OPTIONAL_HEADER.ImageBase
        self.mem = bytes(pe.get_memory_mapped_image()); self.lo, self.hi = self.base, self.base + len(self.mem)
        t = [s for s in pe.sections if s.Name.startswith(b'.text')][0]
        self.text_lo = self.base + t.VirtualAddress; self.text_hi = self.text_lo + t.Misc_VirtualSize
        self.text = self.mem[t.VirtualAddress:t.VirtualAddress + t.Misc_VirtualSize]
        self.md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32); self.md.detail = True
        self.sha256 = __import__('hashlib').sha256(open(path, 'rb').read()).hexdigest()

    def read(self, va, n): o = va - self.base; return self.mem[o:o + n]
    def inside(self, v): return self.lo <= v < self.hi

    def body(self, va, maxn=3000):
        """Instructions reachable inside the function (branches followed, calls not, near tail jumps followed)."""
        seen = {}; todo = [va]
        while todo and len(seen) < maxn:
            a = todo.pop()
            while a not in seen and self.text_lo <= a < self.text_hi:
                ins = next(self.md.disasm(self.read(a, 16), a), None)
                if ins is None: break
                seen[a] = ins
                if ins.mnemonic in ('ret', 'int3', 'jmp'):
                    if ins.mnemonic == 'jmp' and ins.operands and ins.operands[0].type == x86.X86_OP_IMM and abs((ins.operands[0].imm & 0xffffffff) - va) < 0x3000:
                        todo.append(ins.operands[0].imm & 0xffffffff)
                    break
                if ins.group(x86.X86_GRP_JUMP) and ins.operands and ins.operands[0].type == x86.X86_OP_IMM: todo.append(ins.operands[0].imm & 0xffffffff)
                a += ins.size
        return [seen[k] for k in sorted(seen)]

    def norm(self, ins):
        return re.sub(r'0x[0-9a-f]+', lambda m: 'ADDR' if self.inside(int(m.group(0), 16)) else m.group(0), ins.mnemonic + ' ' + ins.op_str)

    def calls(self, b):
        return [i.operands[0].imm & 0xffffffff for i in b if i.mnemonic == 'call' and i.operands and i.operands[0].type == x86.X86_OP_IMM]


kw, tw = Img(KW), Img(TW)
res = {'executables': {'kw': {'path': KW, 'sha256': kw.sha256}, 'tw': {'path': TW, 'sha256': tw.sha256}}}

# ---------------------------------------------------------------- unit_choice_tree
seen = set(); same = 0; diffs = []


def rec(ta, ka, d, path):
    global same
    if (ta, ka) in seen or d > 5: return
    seen.add((ta, ka))
    bt, bk = tw.body(ta), kw.body(ka); nt, nk = [tw.norm(i) for i in bt], [kw.norm(i) for i in bk]
    if nt == nk: same += 1
    else: diffs.append({'tw': hex(ta), 'kw': hex(ka), 'path': path, 'ratio': round(difflib.SequenceMatcher(None, nt, nk, autojunk=False).ratio(), 3),
                        'extra_kw_calls': len(kw.calls(bk)) - len(tw.calls(bt))})
    ct, ck = tw.calls(bt), kw.calls(bk)
    if len(ct) == len(ck):
        for a, b in zip(ct, ck): rec(a, b, d + 1, path + [hex(ta)])


rec(0x7db7da, 0x806c74, 0, [])
res['unit_choice_tree'] = {'passed': same > 100, 'identical': same, 'different': len(diffs), 'differences': diffs}

# ---------------------------------------------------------------- sort_added
def last_call(img, va):
    b = img.body(va); c = img.calls(b); return hex(c[-1]) if c else None


kw_builders = {'0x806871': last_call(kw, 0x806871), '0x8069bc': last_call(kw, 0x8069bc)}
tw_builders = {'0x7d390d': tw.calls(tw.body(0x7d390d)), '0x7d3a4d': tw.calls(tw.body(0x7d3a4d))}
sort_wrapper = kw.calls(kw.body(0x80684e))
res['sort_added'] = {'passed': all(v == '0x80684e' for v in kw_builders.values()) and sort_wrapper == [0x8051ff]
                     and all(len(tw_builders[k]) + 1 == len(kw.calls(kw.body(int(kk, 16)))) for k, kk in zip(tw_builders, kw_builders)),
                     'kw_builders_last_call': kw_builders, 'kw_sort_wrapper_calls': [hex(x) for x in sort_wrapper]}

# ---------------------------------------------------------------- sort_key
ins_step = [kw.norm(i) for i in kw.body(0x7ef1fd)]
builder = [kw.norm(i) for i in kw.body(0x806871)]
key_cmp = 'cmp eax, dword ptr [edi]' in ins_step and 'jbe ADDR' in ins_step
key_src = any(builder[i:i + 4] == ['mov eax, dword ptr [ebx + 0x18]', 'mov eax, dword ptr [eax]', 'mov eax, dword ptr [eax + 4]', 'mov ecx, dword ptr [ADDR]']
              for i in range(len(builder) - 3)) and 'mov dword ptr [ebp - 0x4c], eax' in builder
res['sort_key'] = {'passed': key_cmp and key_src, 'insertion_compares_first_dword_unsigned_greater_first': key_cmp,
                   'first_dword_is_template_data_plus_4': key_src,
                   'note': 'template data dword +4 = low 32 KindOf bits (compiled GameObject payload offset 4: Mammoth 0xa2, MARV 0x80a2, Orca 0x40a2, Arcus 0x100040a2)'}

# ---------------------------------------------------------------- best_anchor
pick_k, pick_t = kw.body(0x7f9208), tw.body(0x7ce6b9)
nk, nt = [kw.norm(i) for i in pick_k], [tw.norm(i) for i in pick_t]
offset_only = sum(1 for op in difflib.SequenceMatcher(None, nt, nk, autojunk=False).get_opcodes() if op[0] != 'equal')
best_case = [i for i in pick_k if i.address >= 0x7f9645][:4]
res['best_anchor'] = {'passed': offset_only <= 1 and [kw.norm(i) for i in best_case[:3]] == ['mov ecx, dword ptr [ebp - 0x28]', 'xorps xmm1, xmm1', 'movss dword ptr [ecx], xmm0'],
                      'kw_vs_tw_differing_runs': offset_only, 'best_case_first_instructions': [f'{i.address:08x} {kw.norm(i)}' for i in best_case]}

# ---------------------------------------------------------------- scorer_identical
a, b = [tw.norm(i) for i in tw.body(0x7c8c0e)], [kw.norm(i) for i in kw.body(0x7f2d2d)]
res['scorer_identical'] = {'passed': a == b, 'instructions': len(a)}

res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict) and 'passed' in v)
(F / 'reports/c40-engine-analysis.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict) and 'passed' in v: print(f'{k:17s}', 'PASS' if v['passed'] else 'FAIL', {x: y for x, y in v.items() if x in ('identical', 'different', 'instructions')})
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
