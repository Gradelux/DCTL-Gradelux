import sys
from ll import *
specs = sys.argv[2].split(";")
img = sys.argv[1]
for k, sp in enumerate(specs):
    p = dict(kv.split("=") for kv in sp.split(",")) if sp else {}
    a, o, i = run(img, **p)
    print(k, sp, i, "minout", float(o.min()), "meanΔ", float((luma(o)-luma(a)).mean()))
    png(o, f"{SP}/n_{k:02d}.png", 0.5)
