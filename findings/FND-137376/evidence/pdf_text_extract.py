#!/usr/bin/env python3
"""Throwaway text extractor for the pinned SHRINCS-Security-Analysis.pdf (public data).
Pure python: parses indirect objects, decompresses FlateDecode streams, builds
code->unicode maps from ToUnicode CMaps, tracks Tf font switches in content
streams and decodes text-showing operands. Prints one page per marker."""
import re, sys, zlib

PDF = sys.argv[1] if len(sys.argv) > 1 else 'SHRINCS-Security-Analysis.pdf'
data = open(PDF, 'rb').read()

# ---- 1. index all indirect objects: objnum -> (dict_bytes, stream_bytes|None)
obj_re = re.compile(rb'(\d+)\s+0\s+obj\b')
objs = {}   # num -> {'dict': bytes, 'stream': bytes|None}
for m in obj_re.finditer(data):
    num = int(m.group(1))
    start = m.end()
    end = data.find(b'endobj', start)
    if end < 0: continue
    chunk = data[start:end]
    sm = re.search(rb'stream\r?\n', chunk)
    if sm:
        d = chunk[:sm.start()]
        sdata = chunk[sm.end():]
        sdata = sdata[:sdata.rfind(b'endstream')]
        try:
            if b'/FlateDecode' in d:
                sdata = zlib.decompress(sdata)
        except Exception:
            sdata = b''  # undecodable stream: skip
        objs[num] = {'dict': d, 'stream': sdata}
    else:
        objs[num] = {'dict': chunk, 'stream': None}

# ---- 2. parse ToUnicode CMaps -> per-cmap code->unicode dicts
def parse_cmap(cmap_bytes):
    text = cmap_bytes.decode('latin1')
    mapping = {}
    # bfchar blocks
    for block in re.findall(r'beginbfchar(.*?)endbfchar', text, re.S):
        for src, dst in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', block):
            code = int(src, 16)
            uni = ''.join(chr(int(dst[i:i+4], 16)) for i in range(0, len(dst), 4))
            mapping[code] = uni
    # bfrange blocks
    for block in re.findall(r'beginbfrange(.*?)endbfrange', text, re.S):
        for lo, hi, dst in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', block):
            lo_i, hi_i = int(lo, 16), int(hi, 16)
            base = int(dst, 16)
            width = len(dst)
            for c in range(lo_i, hi_i + 1):
                h = format(base + (c - lo_i), 'X').zfill(width)
                mapping[c] = ''.join(chr(int(h[i:i+4], 16)) for i in range(0, len(h), 4))
    return mapping

# font dict objnum -> cmap dict
font_cmaps = {}
for num, o in objs.items():
    d = o['dict']
    if b'/ToUnicode' in d:
        m = re.search(rb'/ToUnicode\s+(\d+)\s+0\s+R', d)
        if m and int(m.group(1)) in objs:
            cmap_obj = objs[int(m.group(1))]
            if cmap_obj['stream'] is not None:
                font_cmaps[num] = parse_cmap(cmap_obj['stream'])

# ---- 3. find pages: objnum -> (content stream objnum, font name->objnum)
pages = []
for num, o in objs.items():
    d = o['dict']
    if b'/Type /Page' in d and b'/Contents' in d:
        fonts = {}
        rm = re.search(rb'/Resources\s+(\d+)\s+0\s+R', d)
        res = objs[int(rm.group(1))]['dict'] if rm else d
        fm = re.search(rb'/Font\s*<<(.*?)>>', res, re.S)
        if fm:
            for name, fnum in re.findall(rb'/(\w+)\s+(\d+)\s+0\s+R', fm.group(1)):
                fonts[name.decode()] = int(fnum)
        cm = re.search(rb'/Contents\s+(\d+)\s+0\s+R', d)
        if cm:
            pages.append((num, int(cm.group(1)), fonts))

# ---- 4. decode a PDF literal string (escapes) -> bytes
def decode_literal(b):
    out = bytearray(); i = 0; n = len(b)
    while i < n:
        c = b[i]
        if c != 0x5c:  # backslash
            out.append(c); i += 1; continue
        i += 1
        if i >= n: break
        c2 = b[i]
        if c2 in b'nrtbf():\\':
            out.append({0x6e:10,0x72:13,0x74:9,0x62:8,0x66:12,0x28:40,0x29:41,0x3a:58,0x5c:92}[c2]); i += 1
        elif 0x30 <= c2 <= 0x37:  # octal, up to 3 digits
            oct_digits = []
            while i < n and len(oct_digits) < 3 and 0x30 <= b[i] <= 0x37:
                oct_digits.append(chr(b[i])); i += 1
            out.append(int(''.join(oct_digits), 8) & 0xff)
        elif c2 == 0x0a or c2 == 0x0d:  # line continuation
            i += 1
            if c2 == 0x0d and i < n and b[i] == 0x0a: i += 1
        else:
            out.append(c2); i += 1
    return bytes(out)

def decode_hex(h):
    h = re.sub(rb'\s', b'', h)
    if len(h) % 2: h += b'0'
    return bytes.fromhex(h.decode())

# ---- 5. walk content streams, track fonts, emit text
def extract_text(stream, fonts):
    out = []
    cur_font = None
    cmap = {}
    keylen = 1
    i = 0; n = len(stream)
    def set_font(name):
        nonlocal cmap, keylen, cur_font
        cur_font = name
        fobj = fonts.get(name)
        cmap = font_cmaps.get(fobj, {})
        keylen = 2 if any(k > 255 for k in cmap) else 1
    token = bytearray()
    def flush_and_get_strings(j):
        """from position j (after '(' or '<'), return (decoded_bytes, end_pos)"""
        if stream[j-1:j] == b'(':
            depth = 1; k = j; buf = bytearray()
            while k < n and depth > 0:
                c = stream[k]
                if c == 0x5c:
                    buf.append(c)
                    if k+1 < n: buf.append(stream[k+1])
                    k += 2; continue
                if c == 0x28: depth += 1
                elif c == 0x29:
                    depth -= 1
                    if depth == 0: k += 1; break
                buf.append(c); k += 1
            return decode_literal(bytes(buf)), k
        else:
            k = stream.find(b'>', j)
            if k < 0: k = n
            return decode_hex(stream[j:k]), k + 1
    def map_bytes(bs):
        s = ''
        k = 0
        while k < len(bs):
            if keylen == 2 and k+1 < len(bs):
                code = (bs[k] << 8) | bs[k+1]
                s += cmap.get(code, chr(code)); k += 2
            else:
                code = bs[k]
                s += cmap.get(code, None) or (cmap.get(code | 0x00) or chr(code) if code < 32 else cmap.get(code, chr(code)))
                k += 1
        return s
    while i < n:
        c = stream[i]
        if c == 0x28 or c == 0x3c:
            # a string operand; figure out the operator after it
            bs, i = flush_and_get_strings(i + 1)
            # look ahead for the operator (skipping arrays/whitespace/numbers)
            rest = stream[i:i+12]
            if b'TJ' in rest or b'Tj' in rest or b"'" in rest or b'"' in rest:
                txt = map_bytes(bs)
                if b'TJ' in rest:
                    # TJ array may hold more strings; handle simply: also scan rest of the array
                    pass
                out.append(txt)
            elif b'Td' in rest or b'TD' in rest or b'T*' in rest:
                pass
        else:
            m = re.match(rb'/(\w+)[\s\x00]+[\d.]+\s+Tf', stream[i:i+80])
            if m:
                set_font(m.group(1).decode())
                i += m.end(); continue
            i += 1
    return out

# helper for TJ (uses the font active before the array in the raw stream)
def map_bytes_global(bs, fonts, stream, match):
    # find last Tf before match.start with its font name
    before = stream[:match.start()]
    tf = None
    for m in re.finditer(rb'/(\w+)[\s\x00]+[\d.]+\s+Tf', before):
        tf = m.group(1).decode()
    fobj = fonts.get(tf)
    cmap = font_cmaps.get(fobj, {})
    keylen = 2 if any(k > 255 for k in cmap) else 1
    s = ''; k = 0
    while k < len(bs):
        if keylen == 2 and k+1 < len(bs):
            s += cmap.get((bs[k] << 8) | bs[k+1], chr((bs[k] << 8) | bs[k+1])); k += 2
        else:
            s += cmap.get(bs[k], chr(bs[k])); k += 1
    return s

pages.sort()
page_texts = []
seen_content = set()
for pnum, cnum, fonts in pages:
    if cnum in seen_content: continue
    seen_content.add(cnum)
    st = objs.get(cnum, {}).get('stream')
    if st is None: continue
    # run extractor twice: once for plain Tj/' and once inside TJ arrays
    pieces = extract_text(st, fonts)
    # TJ arrays: strings inside [ ... ] before TJ; do a second pass for those
    tj_out = []
    for arrm in re.finditer(rb'\[(.*?)\]\s*TJ', st, re.S):
        arr = arrm.group(1)
        for sm2 in re.finditer(rb'\((.*?)(?<!\\)\)|<([0-9A-Fa-f\s]+)>', arr, re.S):
            if sm2.group(1) is not None:
                tj_out.append(map_bytes_global(decode_literal(sm2.group(1)), fonts, st, sm2))
            else:
                tj_out.append(map_bytes_global(decode_hex(sm2.group(2)), fonts, st, sm2))
    page_texts.append((pnum, pieces, tj_out))

# ---- 6. emit
full = []
for pnum, pieces, tj_out in page_texts:
    # interleave: simpler to just concatenate both lists per page
    txt = ''.join(pieces) + '\n[[TJ]]' + ''.join(tj_out)
    full.append(f'===== PAGE obj {pnum} =====\n' + txt)
open('sec_analysis_full.txt', 'w').write('\n'.join(full))
print(f"pages: {len(page_texts)}; wrote sec_analysis_full.txt ({sum(len(p) for p in full)} chars)")
