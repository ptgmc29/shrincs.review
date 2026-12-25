# Rewrites every "(uint64_t)X * Y" / "(int64_t)X * Y" product in the given pinned
# files into MC_MULU(X, Y) / MC_MULS(X, Y) calls, leaving VERIFY_CHECK lines alone.
# Usage: python3 instrument.py <src-dir-copy> <file> ...
import re, sys
root = sys.argv[1]
def primary(s, i):
    j = i
    m = re.match(r'[A-Za-z_][A-Za-z0-9_]*', s[j:])
    if not m: return None
    j += m.end()
    while j < len(s):
        if s[j] == '[':
            d = 0; k = j
            while True:
                if s[k] == '[': d += 1
                elif s[k] == ']':
                    d -= 1
                    if d == 0: break
                k += 1
            j = k + 1
        elif s.startswith('->', j) or s[j] == '.':
            j += 2 if s.startswith('->', j) else 1
            m = re.match(r'[A-Za-z_][A-Za-z0-9_]*', s[j:]); j += m.end()
        else: break
    return j
total = 0
for f in sys.argv[2:]:
    p = root + '/' + f
    out = []; n = 0
    for line in open(p).read().split('\n'):
        if 'VERIFY_CHECK' in line: out.append(line); continue
        while True:
            m = re.search(r'\((u?)int64_t\)', line)
            if not m: break
            a0 = m.end(); a1 = primary(line, a0)
            if a1 is None or not line.startswith(' * ', a1): 
                line = line[:m.start()] + '(' + m.group(1) + 'int64_T)' + line[m.end():]; continue
            b0 = a1 + 3; b1 = primary(line, b0)
            if b1 is None:
                line = line[:m.start()] + '(' + m.group(1) + 'int64_T)' + line[m.end():]; continue
            fn = 'MC_MULU' if m.group(1) else 'MC_MULS'
            line = line[:m.start()] + '%s(%s, %s)' % (fn, line[a0:a1], line[b0:b1]) + line[b1:]
            n += 1
        out.append(line.replace('int64_T)', 'int64_t)'))
    open(p, 'w').write('\n'.join(out))
    print(f, n, 'products rewritten'); total += n
print('total', total)
