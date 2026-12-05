"""Parse LENS_T / FILT_T / COAT_T from the DCTL source (single source of truth for docs)."""
import re, os
SRC = os.path.join(os.path.dirname(__file__), "..", "src", "GradeLux_LensLab.dctl")
LCOLS = "fmax fdef fnat fmt coat sq sc se sp fc fcr ast sw swr mic cr sa sar k1 k2 kx mu dec caR caB caL pf dif difr glr gho stk stl fcol trw trg vig pup apr thr".split()
FCOLS = "fine retain skin halo blF blM blB thr knee haze shadow energy tw tm rad stk scol spot glint hstr".split()
def _table(name):
    s = open(SRC).read()
    body = s[s.index(f"__CONSTANT__ float {name}"):]
    body = body[body.index("{") + 1: body.index("};")]
    rows, cur = [], None
    for line in body.splitlines():
        m = re.match(r"\s*//\s*(\d+)\s+(.*)", line)
        if m: cur = m.group(2).strip(); continue
        vals = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?f", line.replace("f,", "f ,")) for v in [v[:-1]]] if False else \
               [float(v.rstrip("f")) for v in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?f", line)]
        if vals: rows.append((cur, vals))
    return rows
def lenses(): return _table("LENS_T")
def filters(): return _table("FILT_T")
if __name__ == "__main__":
    L = lenses(); F = filters()
    print(len(L), [len(v) for _, v in L][:3], L[1][0]); print(len(F), F[1][0], len(F[1][1]))
