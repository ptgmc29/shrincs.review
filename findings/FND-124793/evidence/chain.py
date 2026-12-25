#!/usr/bin/env python3
"""chain.py OBJ SU ROOT|A>B>C ... - sums of the compiler's frame figures along call chains of the library object.
Reads the direct calls of every function from `objdump -dr` of the library object and the frame of every
function from gcc's -fstack-usage file, and prints the chain with the largest sum of frames. Indirect calls
(the two callbacks) are not followed. Written for this record."""
import re, subprocess, sys
obj, su, roots = sys.argv[1], sys.argv[2], sys.argv[3:]
frames = {}
for line in open(su):
    loc, size, _ = line.rstrip("\n").split("\t")
    frames[loc.split(":")[-1]] = int(size)
def frame(fn):
    if fn in frames: return frames[fn]
    base = re.sub(r"\.\d+$", "", fn)           # objdump says .constprop.0, the .su file says .constprop
    return frames.get(base, 0)
calls, cur = {}, None
for line in subprocess.run(["objdump", "-dr", "--no-show-raw-insn", obj], capture_output=True, text=True).stdout.splitlines():
    m = re.match(r"^[0-9a-f]+ <([^>]+)>:$", line)
    if m: cur = m.group(1); calls.setdefault(cur, set()); continue
    if cur is None: continue
    m = re.search(r"\b(?:call|jmp)\w*\s+[0-9a-f]+ <([^>+]+)>$", line) or re.search(r"R_\S+\s+([A-Za-z_][\w.]*)-0x4$", line) or re.search(r"R_386_PC32\s+([A-Za-z_][\w.]*)$", line)
    if m and m.group(1) != cur and not m.group(1).startswith("."): calls[cur].add(m.group(1))
memo = {}
def deepest(fn, seen=()):
    if fn in memo: return memo[fn]
    best = (0, [])
    for c in calls.get(fn, ()):
        if c in seen or c not in calls: continue
        d = deepest(c, seen + (fn,))
        if d[0] > best[0]: best = d
    memo[fn] = (frame(fn) + best[0], [fn] + best[1])
    return memo[fn]
def find(name):                                   # accept a name without the compiler's .constprop/.part suffix
    if name in calls: return name
    c = [f for f in calls if re.sub(r"\.(constprop|part|isra)(\.\d+)*$", "", f) == name]
    return c[0] if c else None
for r in roots:
    if ">" in r:                                  # an explicit chain a>b>c: check every link is a direct call, sum the frames
        names = [find(x) for x in r.split(">")]
        if None in names: print("  chain %s: a function is absent from the object (inlined)" % r); continue
        ok = all(b in calls[a] for a, b in zip(names, names[1:]))
        print("  chain %s: %d bytes = %s%s" % (r.split(">")[0], sum(frame(f) for f in names), " + ".join("%s %d" % (re.sub(r"\.(constprop|part|isra)(\.\d+)*$", "", f), frame(f)) for f in names), "" if ok else "  [A LINK IS NOT A DIRECT CALL]"))
    else:
        total, chain = deepest(find(r))
        print("  largest sum over all direct-call chains below %s: %d bytes = %s" % (r, total, " + ".join("%s %d" % (re.sub(r"\.(constprop|part|isra)(\.\d+)*$", "", f), frame(f)) for f in chain)))
