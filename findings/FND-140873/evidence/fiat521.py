"""Clean-room Python interpreter for the fiat-crypto generated code in
p521 0.14.1 src/arithmetic/field/p521_64.rs (9x58 unsaturated limbs, p = 2^521-1).

Translates the straight-line generated Rust into Python at runtime and
executes it, reproducing the exact raw (unreduced) limb values that the Rust
crate produces. No Rust is compiled or run; this is a source transcription.
Optional argv[1]: path to the generated p521_64.rs file.
"""

import re
import sys

M64 = (1 << 64) - 1
M128 = (1 << 128) - 1

def u64(v): return v & M64
def u128(v): return v & M128
def u8(v): return v & 0xFF
def i8w(v):
    v &= 0xFF
    return v - 256 if v & 0x80 else v
def i64w(v):
    v &= M64
    return v - (1 << 64) if v & (1 << 63) else v
def i128w(v):
    v &= M128
    return v - (1 << 128) if v & (1 << 127) else v

CASTFN = {
    'u64': 'u64', 'u128': 'u128', 'u8': 'u8', 'i8': 'i8w',
    'i64': 'i64w', 'i128': 'i128w',
    'fiat_p521_u1': 'u8', 'fiat_p521_i1': 'i8w',
    'fiat_p521_u2': 'u8', 'fiat_p521_i2': 'i8w',
    'usize': 'u64',
}
WRAP = {
    'u64': 'u64', 'u128': 'u128', 'fiat_p521_u1': 'u8', 'u8': 'u8',
    'fiat_p521_u2': 'u8', 'u2': 'u8',
    'i64': 'i64w', 'i128': 'i128w', 'fiat_p521_i1': 'i8w',
    'fiat_p521_i2': 'i8w', 'i8': 'i8w',
}


CAST_TYPES = r'(u64|u128|i64|i128|u8|i8|fiat_p521_u1|fiat_p521_i1|fiat_p521_u2|fiat_p521_i2|usize)'


def _apply_one_cast(e):
    m = re.search(r'\s+as\s+' + CAST_TYPES, e)
    if not m:
        return None
    # find operand scanning backward from the 'as'
    i = m.start() - 1
    while i >= 0 and e[i] == ' ':
        i -= 1
    if i < 0:
        raise SyntaxError(f'cast with no operand: {e!r}')
    if e[i] == ')':
        depth, j = 1, i - 1
        while depth and j >= 0:
            if e[j] == ')':
                depth += 1
            elif e[j] == '(':
                depth -= 1
            j -= 1
        if depth:
            raise SyntaxError(f'unbalanced parens in cast: {e!r}')
        inner = e[j + 2:i]
        pre = e[:j + 1]
        post_start = i + 1
    else:
        j = i
        while j >= 0 and (e[j].isalnum() or e[j] == '_'):
            j -= 1
        inner = e[j + 1:i + 1]
        pre = e[:j + 1]
        post_start = i + 1
    typ = m.group(1)
    return pre + f'{CASTFN[typ]}({inner})' + e[post_start:m.start()] + e[m.end():]


def trans_expr(e):
    # IndexConst reads: (*IndexConst(arg).index(N)) or (*IndexConst(&mut arg).index_mut(N))
    e = re.sub(r'\(\*IndexConst\((?:&mut )?(\w+)\)\.index(?:_mut)?\((\d+)\)\)', r'(\1[\2])', e)
    # double bitwise NOT on a u1: identity
    e = re.sub(r'!\(!(\w+)\)', r'(\1)', e)
    # single bitwise NOT on u64
    e = re.sub(r'!(\w+)\b', r'(_bwn(\1))', e)
    # casts: (EXPR) as TYPE  -- innermost first
    while True:
        nxt = _apply_one_cast(e)
        if nxt is None:
            break
        e = nxt
    return e


def parse_functions(src):
    fns = {}
    for m in re.finditer(r'pub const fn (\w+)\(([^)]*)\)\s*\{', src):
        name, params = m.group(1), m.group(2)
        start = m.end()
        depth, i = 1, start
        while depth and i < len(src):
            if src[i] == '{':
                depth += 1
            elif src[i] == '}':
                depth -= 1
            i += 1
        fns[name] = (params, src[start:i - 1])
    return fns


def build(src_path):
    src = open(src_path).read()
    fns = parse_functions(src)
    env = {'u64': u64, 'u128': u128, 'u8': u8, 'i8w': i8w, 'i64w': i64w, 'i128w': i128w,
           '_bwn': lambda v: M64 ^ v}
    built = {}
    for name, (params, body) in fns.items():
        plist = [p.strip() for p in params.split(',') if p.strip()]
        outs = []   # (varname, zerosize) for &mut out params
        ins = []
        for p in plist:
            p2 = p[4:] if p.startswith('mut ') else p
            var, _, typ = p2.partition(':')
            var = var.strip()
            typ = typ.strip()
            if typ.startswith('&mut '):
                if '[u8; 66]' in typ:
                    outs.append((var, 66))
                elif 'fiat_p521' in typ:
                    outs.append((var, 9))
                else:
                    outs.append((var, None))
            else:
                ins.append(var)
        lines = []
        for var, size in outs:
            if size is None:
                lines.append(f'    {var} = 0')
            else:
                lines.append(f'    {var} = [0] * {size}')
        # helper-style: *out1 = x2; statements => collect into returns
        rets = []
        body_lines = body.splitlines()
        for L in body_lines:
            L = L.strip()
            if not L:
                continue
            m = re.match(r'let (\w+)\s*:\s*([\w\s]+?)\s*=\s*(.+);$', L)
            if m:
                var, typ, expr = m.group(1), m.group(2).strip(), m.group(3)
                w = WRAP.get(typ, 'u64')
                lines.append(f'    {var} = {w}({trans_expr(expr)})')
                continue
            m = re.match(r'\*IndexConst\(&mut (\w+)\)\.index_mut\((\d+)\)\s*=\s*(.+);$', L)
            if m:
                lines.append(f'    {m.group(1)}[{m.group(2)}] = {trans_expr(m.group(3))}')
                continue
            m = re.match(r'\*(\w+)\s*=\s*(.+);$', L)
            if m:
                lines.append(f'    {m.group(1)} = {trans_expr(m.group(2))}')
                continue
            m = re.match(r'(\w+)\[(\d+)\]\s*=\s*(.+);$', L)
            if m:
                lines.append(f'    {m.group(1)}[{m.group(2)}] = {trans_expr(m.group(3))}')
                continue
            m = re.match(r'(\w+)\(([^;]*)\);$', L)
            if m and m.group(1).startswith('fiat_p521'):
                fname, argstr = m.group(1), m.group(2)
                args = [a.strip() for a in argstr.split(',')] if argstr.strip() else []
                outvars, inargs = [], []
                for a in args:
                    if a.startswith('&mut '):
                        tgt = a[5:].strip()
                        tgt = re.sub(r'\*IndexConst\((?:&mut )?(\w+)\)\.index(?:_mut)?\((\d+)\)', r'\1[\2]', tgt)
                        outvars.append(tgt)
                    elif a.startswith('&'):
                        inargs.append(trans_expr(a[1:]))
                    else:
                        inargs.append(trans_expr(a))
                call = f'{fname}({", ".join(inargs)})'
                if outvars:
                    lines.append(f'    {", ".join(outvars)} = {call}')
                else:
                    lines.append(f'    {call}')
                continue
            if L.startswith('let mut '):
                m2 = re.match(r'let mut (\w+)\s*:\s*([\w\s]+?)\s*=\s*(.+);$', L)
                if m2:
                    var, typ, expr = m2.group(1), m2.group(2).strip(), m2.group(3)
                    w = WRAP.get(typ, 'u64')
                    lines.append(f'    {var} = {w}({trans_expr(expr)})')
                    continue
            raise SyntaxError(f'unhandled line in {name}: {L!r}')
        # helpers assign via *out1 = ...; return them in out-param order
        if any(l.startswith('    *') for l in body_lines) and all(
                not re.match(r'\*IndexConst', l.strip()) for l in body_lines if l.strip().startswith('*')):
            pass
        retvars = [v for v, _ in outs]
        if name.startswith('fiat_p521_addcarryx') or name.startswith('fiat_p521_subborrowx') or 'cmovznz' in name:
            argnames = ins
            py = f"def {name}({', '.join(ins)}):\n" + '\n'.join(lines) + f"\n    return ({', '.join(retvars)})\n"
        else:
            py = f"def {name}({', '.join(ins)}):\n" + '\n'.join(lines) + f"\n    return {retvars[0] if len(retvars) == 1 else '(' + ', '.join(retvars) + ')'}\n"
        ns = {}
        exec(py, env, ns)
        env[name] = ns[name]
        built[name] = ns[name]
    return built


FIAT = build(sys.argv[1] if len(sys.argv) > 1 else '/work/w5/task/pinned/p521-0.14.1/p521_64-0141.rs')

P = (1 << 521) - 1
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783b2b20fdd5c9af9b8b90c4c32b39e6c1e0f9d731f4d33c952150c9b8c2
# NOTE: N placeholder replaced at import time by callers that know the order;
# correct order loaded from lib source by experiments module.


def fe_eval(l):
    return sum((l[i] & M64) << (58 * i) for i in range(9))


def relax(t):
    return FIAT['fiat_p521_relax'](t)


def fe_add(a, b):
    return FIAT['fiat_p521_carry_add'](a, b)


def fe_sub(a, b):
    return FIAT['fiat_p521_carry_sub'](a, b)


def fe_neg(a):
    return FIAT['fiat_p521_carry_opp'](a)


def fe_mul(a, b):
    return FIAT['fiat_p521_carry_mul'](relax(a), relax(b))


def fe_square(a):
    return FIAT['fiat_p521_carry_square'](relax(a))


def fe_sqn(a, n):
    x = list(a)
    for _ in range(n):
        x = fe_square(x)
    return x


def fe_sqrt_raw(a):
    # sqrt() = self.sqn(519); CtOption check on sqrt.square()==self (not modeled; inputs are QRs)
    return fe_sqn(a, 519)


def fe_to_bytes66(t):
    return bytes(FIAT['fiat_p521_to_bytes'](list(t)))  # little-endian per postcondition


def fe_canonical(t):
    return int.from_bytes(fe_to_bytes66(t), 'little')


def fe_from_canonical(v):
    assert 0 <= v < P
    return FIAT['fiat_p521_from_bytes'](list(v.to_bytes(66, 'little')))


def fe_from_uint_unchecked(v):
    # 0.14.1 from_uint_unchecked(w: Uint) = Self(fiat_p521_from_bytes(&bytes_to_uint-ish LE bytes))
    return FIAT['fiat_p521_from_bytes'](list(v.to_bytes(66, 'little')))


def fe_is_odd_raw(t):
    return t[0] & 1


def fe_is_odd_canonical(t):
    return fe_canonical(t) & 1
