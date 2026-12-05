"""Test helpers: run the CPU build of the DCTL and analyse output."""
import numpy as np, subprocess, json, os
from PIL import Image
SP = "/tmp/claude-0/s/701532359093/scratchpad"
T = SP + "/tests"
DRV = os.path.dirname(os.path.abspath(__file__)) + "/driver"

def load(name):
    w, h = map(int, name.split("_")[1].split("x"))
    a = np.fromfile(f"{T}/{name}.raw", np.float32).reshape(3, h, w)
    return a, w, h

def run(name, **p):
    a, w, h = load(name)
    out = SP + "/out.raw"
    args = [DRV, f"{T}/{name}.raw", str(w), str(h), out] + [f"{k}={v}" for k, v in p.items()]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr)
    info = json.loads(r.stdout)
    o = np.fromfile(out, np.float32).reshape(3, h, w)
    info["nonfinite"] = int((~np.isfinite(o)).sum())
    return a, o, info

def png(arr, path, scale=1):
    img = np.clip(arr.transpose(1, 2, 0), 0, 1) ** (1 / 1.0)
    im = Image.fromarray((img * 255 + 0.5).astype(np.uint8))
    if scale != 1: im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    im.save(path)

def luma(a): return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2]
