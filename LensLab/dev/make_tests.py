"""Synthetic test images (Rec.709 Gamma 2.4 code values, planar float32)."""
import numpy as np, os, sys
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def save(name, img):
    img = np.ascontiguousarray(img.astype(np.float32))
    h, w, _ = img.shape
    img.transpose(2, 0, 1).tofile(f"{OUT}/{name}_{w}x{h}.raw")

def chart(w, h):
    """Resolution / distortion chart: grid lines, siemens stars, gray ramp, colour patches, skin."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / w; v = y / h
    img = np.full((h, w, 3), 0.45, np.float32)
    s = min(w, h)
    # grid every 1/16 of short side
    step = s / 16
    lw = max(1, s // 540)
    grid = ((np.mod(x, step) < lw) | (np.mod(y, step) < lw))
    img[grid] = 0.1
    # siemens stars: centre, corners, mid edges
    for cx, cy in [(0.5, 0.5), (0.1, 0.12), (0.9, 0.12), (0.1, 0.88), (0.9, 0.88), (0.5, 0.12), (0.1, 0.5)]:
        dx = x - cx * w; dy = y - cy * h
        r = np.hypot(dx, dy); a = np.arctan2(dy, dx)
        m = r < 0.08 * s
        star = (np.sin(a * 36) > 0).astype(np.float32) * 0.85 + 0.05
        img[m] = star[m][:, None]
    # gray ramp band
    band = (v > 0.62) & (v < 0.68) & (u > 0.2) & (u < 0.8)
    ramp = (u - 0.2) / 0.6
    img[band] = ramp[band][:, None]
    # colour patches incl skin tones
    cols = [(0.75, 0.55, 0.45), (0.62, 0.42, 0.33), (0.45, 0.30, 0.22), (0.2, 0.55, 0.25), (0.15, 0.3, 0.7), (0.8, 0.15, 0.15), (0.9, 0.8, 0.2), (0.7, 0.2, 0.6)]
    for i, c in enumerate(cols):
        m = (v > 0.72) & (v < 0.8) & (u > 0.2 + i * 0.075) & (u < 0.2 + i * 0.075 + 0.07)
        img[m] = c
    # fine texture patch (noise-like detail)
    m = (v > 0.3) & (v < 0.45) & (u > 0.65) & (u < 0.8)
    img[m] = (0.35 + 0.15 * rng.standard_normal(m.sum()))[:, None]
    return np.clip(img, 0, 1)

def night(w, h):
    """Dark scene with point and extended lights, superwhites and noise."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    s = min(w, h)
    img = np.full((h, w, 3), 0.06, np.float32) + 0.015 * rng.standard_normal((h, w, 3)).astype(np.float32)
    lights = [(0.2, 0.3, 0.004, (1.0, 0.9, 0.7)), (0.35, 0.3, 0.008, (1.2, 1.1, 1.0)), (0.5, 0.5, 0.02, (1.0, 1.0, 1.0)),
              (0.7, 0.35, 0.002, (1.0, 0.95, 0.9)), (0.8, 0.7, 0.012, (1.0, 0.3, 0.2)), (0.15, 0.75, 0.03, (0.9, 0.95, 1.0)),
              (0.62, 0.8, 0.006, (50.0, 50.0, 50.0))]
    for cx, cy, r, c in lights:
        m = np.hypot(x - cx * w, y - cy * h) < max(r * s, 1.0)
        img[m] = c
    # window (extended highlight) and a lit wall
    img[(x > 0.42 * w) & (x < 0.47 * w) & (y > 0.1 * h) & (y < 0.25 * h)] = 1.0
    img[(x > 0.05 * w) & (x < 0.3 * w) & (y > 0.9 * h)] = 0.55
    return img

def portrait(w, h):
    """Synthetic backlit portrait: skin-tone face disk with texture, hair rim highlight, bright window."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    s = min(w, h)
    img = np.zeros((h, w, 3), np.float32)
    img[:] = np.array([0.25, 0.3, 0.28]) * (0.7 + 0.3 * (y / h))[..., None]
    img[x > 0.7 * w] = 0.98   # bright window
    d = np.hypot((x - 0.45 * w) / 0.85, y - 0.5 * h) / (0.33 * s)
    face = d < 1
    tex = 0.02 * rng.standard_normal((h, w)).astype(np.float32)
    shade = (0.9 - 0.25 * d)
    skin = np.array([0.78, 0.58, 0.48], np.float32)
    img[face] = (skin[None, :] * shade[face][:, None] + tex[face][:, None])
    rim = (d > 0.97) & (d < 1.03) & (x > 0.45 * w)
    img[rim] = 1.0
    # eyes and lips for detail
    for ex in (0.39, 0.51):
        img[np.hypot(x - ex * w, y - 0.45 * h) < 0.025 * s] = (0.08, 0.06, 0.05)
    img[(np.abs(x - 0.45 * w) < 0.06 * s) & (np.abs(y - 0.62 * h) < 0.015 * s)] = (0.62, 0.28, 0.28)
    return np.clip(img, -0.02, 1.0)

save("chart", chart(1920, 1080))
save("chart", chart(3840, 2160))
save("chart", chart(1080, 1920))     # vertical
save("night", night(1920, 1080))
save("portrait", portrait(1920, 1080))
save("chart", chart(1440, 1440))     # square
save("chart", chart(2048, 858))      # scope
print("done")
