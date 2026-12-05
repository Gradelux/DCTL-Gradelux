"""Scale columns of LENS_T in the DCTL source. usage: retune.py col=factor ..."""
import re, sys
p = sys.argv[1]; s = open(p).read()
start = s.index("__CONSTANT__ float LENS_T"); body0 = s.index("{", start) + 1; end = s.index("};", body0)
body = s[body0:end]
lines = body.split("\n")
scales = {int(a.split("=")[0]): float(a.split("=")[1]) for a in sys.argv[2:]}
out = []
for ln in lines:
    if ln.strip().startswith("//") or not ln.strip():
        out.append(ln); continue
    vals = [v.strip() for v in ln.strip().rstrip(",").split(",")]
    assert len(vals) == 40, (len(vals), ln)
    nums = [float(v.rstrip("f")) for v in vals]
    for c, f in scales.items(): nums[c] = round(nums[c] * f, 4)
    trail = "," if ln.rstrip().endswith(",") else ""
    groups = [(0,6),(6,14),(14,18),(18,23),(23,27),(27,34),(34,40)]
    txt = " " + ", ".join(",".join(f"{n:g}f" if "." in f"{n:g}" else f"{n:g}.0f" for n in nums[a:b]) for a, b in groups) + trail
    out.append(txt)
s = s[:body0] + "\n".join(out) + s[end:]
open(p, "w").write(s)
print("ok")
