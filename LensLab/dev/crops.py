"""100% crops: centre + corner star for chosen profiles. usage: crops.py img out.png 'lp=..,k=v;...'"""
import sys
from ll import *
from PIL import ImageDraw
img, out, specs = sys.argv[1], sys.argv[2], sys.argv[3].split(";")
boxes = [tuple(map(int, b.split(","))) for b in (sys.argv[4] if len(sys.argv) > 4 else "860,440,200,200;92,30,200,200").split(";")]
tiles = []
for sp in specs:
    p = dict(kv.split("=") for kv in sp.split(",")) if sp else {}
    a, o, i = run(img, **p)
    for (x, y, bw, bh) in boxes:
        tiles.append((sp or "source", o[:, y:y+bh, x:x+bw]))
cols = len(boxes)
tw = max(t[1].shape[2] for t in tiles); th = max(t[1].shape[1] for t in tiles)
sheet = Image.new("RGB", (cols * (tw + 4), len(specs) * (th + 16)), (15, 15, 15))
d = ImageDraw.Draw(sheet)
for k, (lab, t) in enumerate(tiles):
    x, y = (k % cols) * (tw + 4), (k // cols) * (th + 16)
    im = Image.fromarray((np.clip(t.transpose(1, 2, 0), 0, 1) * 255 + .5).astype(np.uint8))
    sheet.paste(im, (x, y + 16)); d.text((x + 2, y + 2), lab[:40], fill=(220, 220, 220))
sheet.save(out)
