"""Edit LENS_T cells in place: setcell.py 'row:col=val,...'  (col by name or index)"""
import re, sys
from tables import SRC, LCOLS
s = open(SRC).read()
start = s.index("__CONSTANT__ float LENS_T"); end = s.index("};", start)
body = s[start:end].split("\n")
edits = {}
for e in sys.argv[1].split(","):
    rc, v = e.split("="); r, c = rc.split(":")
    edits.setdefault(int(r), {})[LCOLS.index(c) if not c.isdigit() else int(c)] = float(v)
row = -1
for n, line in enumerate(body):
    if re.match(r"\s*//\s*\d+\s", line): row = int(line.split()[1]); continue
    if row in edits and re.search(r"-?\d+(?:\.\d+)?f", line):
        nums = re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?f", line)
        it = iter(range(len(nums)))
        def sub(m):
            k = next(it)
            return (f"{edits[row][k]:g}" + ("" if "." in f"{edits[row][k]:g}" else ".0") + "f") if k in edits[row] else m.group(0)
        body[n] = re.sub(r"-?\d+(?:\.\d+)?(?:e-?\d+)?f", sub, line)
        print(row, "->", body[n].strip()[:120]); row = -1
open(SRC, "w").write(s[:start] + "\n".join(body) + s[end:])
