import json, os, sys, tempfile
def write(path, entries):  # own model of script_assets.py L55-66
    existing = []
    try:
        with open(path, encoding="utf8") as f:
            existing = json.load(f)
    except FileNotFoundError:
        pass
    with open(path, "w", encoding="utf8") as f:
        json.dump(existing + entries, f, indent=1)
        f.write("\n")
cases = {"empty":b"", "whitespace":b" \n", "truncated":b'[{"a":1', "bom":b'\xef\xbb\xbf[]', "object":b'{"a":1}', "string":b'"x"', "number":b'5', "null":b'null', "true":b'true', "emptyarray":b'[]', "arrayofscalars":b'[1,2]'}
d = tempfile.mkdtemp()
for n, raw in cases.items():
    p = os.path.join(d, n+".json"); open(p,"wb").write(raw)
    try:
        write(p, [{"comment":"x"}]); r="ok"
    except Exception as e:
        r = type(e).__name__
    after = open(p,"rb").read()
    print(f"{n:16} {r:18} before={len(raw)}B after={len(after)}B intact={after==raw}")
# second run after truncation
p=os.path.join(d,"object.json")
try: write(p,[{}])
except Exception as e: print("object rerun after truncation:", type(e).__name__, "size", os.path.getsize(p))
