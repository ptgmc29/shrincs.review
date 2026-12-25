# Convert the pinned shared vectors to one line per vector: pubkey msg ctx sig valid comment
import json, sys
d = json.load(open(sys.argv[1]))
with open(sys.argv[2], "w") as f:
    for v in d:
        f.write(" ".join([v["pubkey"] or "-", v["msg"] or "-", v["ctx"] or "-", v["sig"] or "-",
                          "1" if v["valid"] else "0", v["comment"].replace(" ", "_")]) + "\n")
print(len(d), "vectors")
