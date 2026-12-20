import json, numpy as np
exec(open("spillcx.py").read().split('print("ref"')[0])
order = [tuple(p) for p in json.load(open("spill_order.json"))]
print("ref", np.round(ev(base), 2))
for k, cx in [(6, 0.08), (6, 0.12), (8, 0.05), (9, 0.03)]:
    sel = set(order[:k]); r = json.loads(json.dumps(base))
    for fc in r["facets"]:
        ixm = fc["ix"] if fc["ix"] < 6 else 11 - fc["ix"]
        if (fc["iz"], ixm) in sel: fc["cx"] = cx
    print(k, cx, np.round(ev(r), 2), flush=True)
