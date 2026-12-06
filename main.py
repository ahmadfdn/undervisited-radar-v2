import json, os
from math import exp, log, prod

def fit(data):
    ys = [log(x or 1) for x in data]
    n = len(ys)
    d = n * (n * n - 1) / 12
    b = sum((2 * i + 1 - n) * y for i, y in enumerate(ys)) / (2 * d) if d else 0
    return b, sum(ys) / n + d * b * (n - 1) / (2 * d + 4), d, ys

src = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
dst = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
for name in sorted(os.listdir(src)):
    if not name.endswith(".in"):
        continue
    est = []
    rows = []
    for g in json.load(open(f"{src}/{name}"))["games"]:
        v = g["visits"]
        dv = g["daily_visits"]
        if dv:
            (est.append(fit(dv)[0]) if v >= 25000 else rows.append((v, dv, g)))
    wb = sorted(est)[len(est) // 2] if est else 0
    out = []
    for v, dv, g in rows:
        age = g["days_since_release"] or 1
        b, ye, d, ys = fit(dv[-age:])
        if any(y - x > 1.1 for x, y in zip(ys, ys[1:])):
            continue
        bs = (d * b + 15 * wb) / (d + 15)
        sp = min(10 * g["favorites"] / (v or 1), 1) + min(g["avg_session_min"] / 22, 1)
        z = 4.78 + 1.69 * (ye - log(1e5 - v)) + (4.54 + 8.43 * sp if bs > 0 else 11.5) * bs + 0.21 * sp + 41.8 * wb - (1.74 * max(0, ys[0] - 7) if age <= 5 else 0)
        if z > -3.9:
            out.append((-1 / (1 + exp(-z)), g["id"]))
    out.sort()
    ans = [i for p, i in out[:10] if -p >= 0.18] or [out[0][1]] if out and -out[0][0] >= 0.85 * prod(1 + p for p, _ in out) else []
    json.dump(ans, open(f"{dst}/{name[:-3]}.out", "w"))
