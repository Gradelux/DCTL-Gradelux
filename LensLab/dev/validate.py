"""Full CPU validation suite. usage: validate.py [section ...]  (identity res controls quality aperture filters distinct)"""
import sys
from ll import *
secs = sys.argv[1:] or ["identity", "badinput", "scale", "temporal", "res", "controls", "quality", "aperture", "filters", "distinct"]
def box2(x):  # 2x box downsample (3,H,W)
    return 0.25 * (x[:, 0::2, 0::2] + x[:, 1::2, 0::2] + x[:, 0::2, 1::2] + x[:, 1::2, 1::2])
def hf(x):    # high-frequency energy of luma
    y = luma(x); return float(np.abs(y[:, 1:] - y[:, :-1]).mean() + np.abs(y[1:] - y[:-1]).mean())

if "identity" in secs:
    print("== IDENTITY (max |out-src|, must be exactly 0)")
    for img, p, lab in [("chart_1920x1080", {}, "import defaults"),
                        ("night_1920x1080", dict(lensProfile=13, filterType=17, filterStrength=5, globalMix=0), "Global Mix 0, heavy setup"),
                        ("night_1920x1080", dict(filterType=5, filterStrength=0), "filter strength Off"),
                        ("night_1920x1080", dict(lensProfile=13, lensStrength=0), "Lens Strength 0"),
                        ("night_1920x1080", dict(lensProfile=25, filterType=1, filterMix=0, lensStrength=0), "filter mix 0 + strength 0"),
                        ("chart_1920x1080", dict(beforeAfter=1, wipePos=100, lensProfile=13), "Before/After wipe 100")]:
        a, o, i = run(img, **p)
        print(f"  {lab:28s} max|d|={float(np.abs(o - a).max()):.3g} nan={i['nonfinite']} oob={i['oob']}")

if "badinput" in secs:
    print("== BAD INPUT (NaN / +Inf / -Inf / -3.0 pixels injected into the night scene)")
    for p in (dict(lensProfile=25), dict(lensProfile=13, filterType=17, filterStrength=5, ghostAmt=100), dict(filterType=1, filterStrength=4)):
        a, o, i = run("nightbad_1920x1080", **p)
        bad_in = ~np.isfinite(a).all(0); bad_out = ~np.isfinite(o).all(0)
        spread = int((bad_out & ~bad_in).sum())
        print(f"  {str(p):60s} non-finite out={int(bad_out.sum())} (injected {int(bad_in.sum())}, spread to others={spread}) oob={i['oob']} min={float(np.nanmin(np.where(np.isfinite(o), o, np.nan))):+.3f}")

if "scale" in secs:
    print("== SCALE INDEPENDENCE (same picture at 1080p and 2x upscaled 4K; 4K result box-downsampled)")
    for lp, extra in ((13, {}), (25, {}), (0, dict(filterType=1, filterStrength=4))):
        a1, o1, i1 = run("chart_1920x1080", lensProfile=lp, **extra)
        a4, o4, i4 = run("chartup_3840x2160", lensProfile=lp, **extra)
        d1 = o1 - a1; d4 = box2(o4 - a4)
        rel = float(np.abs(d1 - d4).mean() / max(np.abs(d1).mean(), 1e-9))
        corr = float(np.corrcoef(d1.ravel(), d4.ravel())[0, 1])
        print(f"  lp{lp:<2d} {str(extra):38s} effect corr={corr:.3f} rel.err={rel:.3f}  ms 1080={i1['ms']:.0f} 4K={i4['ms']:.0f}")

if "temporal" in secs:
    print("== TEMPORAL STABILITY (scene moved 3 px right; result moved back and compared)")
    # Distortion and ghosts legitimately move differently from the scene (a real
    # lens does the same), so they are also tested switched off: what remains
    # must be translation invariant apart from the slow radial variation.
    for p in (dict(lensProfile=25), dict(lensProfile=4), dict(lensProfile=13, ghostAmt=100),
              dict(lensProfile=25, distortionAmt=-100, chromaticAb=-100, anaStrength=-100),
              dict(lensProfile=4, distortionAmt=-100, chromaticAb=-100), dict(filterType=10, filterStrength=4), dict(filterType=19, filterStrength=4)):
        a, o, _ = run("night_1920x1080", **p); b, s2, _ = run("nightshift_1920x1080", **p)
        d = o - a; ds = (s2 - b)[:, :, 3:]; d = d[:, :, :-3]
        crop = (slice(None), slice(40, -40), slice(40, -40))
        rel = float(np.abs(d[crop] - ds[crop]).mean() / max(np.abs(d[crop]).mean(), 1e-9))
        mx = float(np.abs(d[crop] - ds[crop]).max())
        print(f"  {str(p):48s} rel.change={rel:.4f} max abs change={mx:.4f}")

if "res" in secs:
    print("== RESOLUTION / ASPECT")
    for lp in (13, 25):
        a1, o1, i1 = run("chart_1920x1080", lensProfile=lp)
        a4, o4, i4 = run("chart_3840x2160", lensProfile=lp)
        d1 = o1 - a1; d4 = box2(o4 - a4)
        rel = float(np.abs(d1 - d4).mean() / max(np.abs(d1).mean(), 1e-9))
        corr = float(np.corrcoef(d1.ravel(), d4.ravel())[0, 1])
        print(f"  profile {lp}: 1080p vs 4K (box 2x) effect corr={corr:.3f} rel.err={rel:.3f}  ms 1080={i1['ms']:.0f} 4K={i4['ms']:.0f}")
    for img in ("chart_1080x1920", "chart_1440x1440", "chart_2048x858"):
        for lp in (13, 25):
            a, o, i = run(img, lensProfile=lp, filterType=1, filterStrength=3)
            print(f"  {img:17s} lp{lp}: nan={i['nonfinite']} oob={i['oob']} meanΔY={float((luma(o) - luma(a)).mean()):+.4f}")

if "controls" in secs:
    print("== CONTROLS (mean|Δ| vs the same setup with the control at default; FAIL if < 1e-4)")
    base = dict(lensProfile=4, qualityMode=0)
    tests = [("lensStrength", 200, {}), ("lensStrength", 50, {}), ("apertureChar", 8, {}), ("apertureChar", 1, dict(apertureChar=8)), ("focalChar", 1, {}), ("focalChar", 12, {}),
             ("lensCoating", 1, {}), ("lensCoating", 6, {}), ("filterType", 1, {}), ("filterStrength", 5, dict(filterType=1)), ("filterMix", 30, dict(filterType=1)),
             ("globalMix", 50, {}), ("qualityMode", 2, {}),
             ("opticalSoftness", 100, {}), ("opticalSoftness", -100, {}), ("centerSharpness", 100, {}), ("centerSharpness", -100, {}),
             ("microcontrast", 100, {}), ("microcontrast", -100, {}), ("edgeSoftness", 100, {}), ("edgeSoftness", -100, {}),
             ("fieldCurvature", 100, {}), ("fieldCurvature", -100, {}), ("sphericalAb", 100, {}), ("sphericalAb", -100, {}),
             ("swirlAmt", 100, {}), ("swirlAmt", -100, {}), ("chromaticAb", 100, {}), ("chromaticAb", -100, {}),
             ("purpleFringe", 100, {}), ("purpleFringe", -100, {}), ("distortionAmt", 100, {}), ("distortionAmt", -100, {}),
             ("anaCharacter", 5, {}), ("anaCharacter", 1, dict(lensProfile=21)), ("anaStrength", 100, dict(lensProfile=21)), ("anaStrength", -100, dict(lensProfile=21)),
             ("diffusionAmt", 100, {}), ("diffusionAmt", -100, {}), ("diffusionRadius", 100, {}), ("diffusionRadius", -100, {}),
             ("hlThreshold", 100, {}), ("hlThreshold", -100, {}), ("veilingGlare", 100, {}), ("veilingGlare", -100, {}),
             ("flareIntensity", 100, {}), ("flareIntensity", -100, dict(lensProfile=21)), ("flareLength", 100, dict(lensProfile=21)), ("flareWidth", 100, dict(lensProfile=21)),
             ("flareColor", 5, dict(lensProfile=21)), ("flareDirection", 2, dict(lensProfile=21)), ("ghostAmt", 100, {}),
             ("vignetteAmt", 100, {}), ("vignetteAmt", -100, {}), ("vignetteRadius", 100, {}), ("vignetteSoftness", 100, {}),
             ("centerX", 50, {}), ("centerY", 50, {}), ("compZoom", 10, {}), ("autoComp", 0, {}),
             ("tiltShift", 100, {}), ("prismSep", 100, {}), ("diffDirection", 100, {}), ("lensAsymmetry", 100, {}),
             ("beforeAfter", 1, {}), ("wipePos", 20, dict(beforeAfter=1))]
    cache = {}
    fails = 0
    for k, v, extra in tests:
        p0 = dict(base, **extra); key = tuple(sorted(p0.items()))
        if key not in cache: cache[key] = run("chart_1920x1080", **p0)[1]
        a, o, i = run("chart_1920x1080", **dict(p0, **{k: v}))
        m = float(np.abs(o - cache[key]).mean()); ok = m > 1e-4 and i["nonfinite"] == 0 and i["oob"] == 0
        fails += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {k:16s}={v:<5} {str(extra):24s} mean|Δ|={m:.5f} nan={i['nonfinite']} oob={i['oob']}")
    print(f"  controls failing: {fails}")
    # Neutral Custom: positive sliders must build a look from nothing
    print("  -- on Neutral Custom (+ sliders must act on their own)")
    a0 = run("chart_1920x1080", qualityMode=0)[0]
    for k in ["opticalSoftness", "centerSharpness", "microcontrast", "edgeSoftness", "fieldCurvature", "sphericalAb", "swirlAmt", "chromaticAb", "purpleFringe",
              "distortionAmt", "diffusionAmt", "veilingGlare", "flareIntensity", "ghostAmt", "vignetteAmt", "tiltShift", "prismSep", "lensAsymmetry"]:
        a, o, i = run("chart_1920x1080", qualityMode=0, **{k: 100})
        m = float(np.abs(o - a).mean())
        print(f"  {'ok  ' if m > 1e-4 else 'FAIL'} Neutral {k:16s}=100 mean|Δ|={m:.5f} nan={i['nonfinite']}")

if "quality" in secs:
    print("== QUALITY MODES (same look in every mode)")
    for lp, img in ((13, "chart_1920x1080"), (25, "night_1920x1080")):
        r = [run(img, lensProfile=lp, qualityMode=q) for q in (0, 1, 2)]
        a = r[0][0]; d = [o - a for _, o, _ in r]
        for q, lab in ((0, "Fast"), (1, "Balanced")):
            rel = float(np.abs(d[q] - d[2]).mean() / max(np.abs(d[2]).mean(), 1e-9))
            print(f"  lp{lp} {img.split('_')[0]:5s} {lab:8s} vs Ultra: rel.diff={rel:.3f}  ms={r[q][2]['ms']:.0f} (Ultra {r[2][2]['ms']:.0f})")

if "aperture" in secs:
    print("== APERTURE / FOCAL / COATING behaviour (profile 13)")
    a = run("chart_1920x1080")[0]
    H, W = a.shape[1:]
    corner = (slice(None), slice(0, H // 4), slice(0, W // 4)); centre = (slice(None), slice(H * 3 // 8, H * 5 // 8), slice(W * 3 // 8, W * 5 // 8))
    print("  aperture  corner-HF%  centre-HF%  corner-luma%")
    for ap, lab in ((1, "wide"), (4, "f/2"), (5, "f/2.8"), (6, "f/4"), (8, "f/8"), (10, "f/16")):
        o = run("chart_1920x1080", lensProfile=13, apertureChar=ap)[1]
        print(f"  {lab:8s} {100 * hf(o[corner]) / hf(a[corner]):9.1f} {100 * hf(o[centre]) / hf(a[centre]):10.1f} {100 * luma(o[corner]).mean() / luma(a[corner]).mean():12.1f}")
    print("  focal     corner-HF%  corner-luma%  max-geometric-shift(px, edge row)")
    for fl, lab in ((1, "18mm"), (6, "50mm"), (12, "135mm")):
        o = run("chart_1920x1080", lensProfile=13, focalChar=fl)[1]
        print(f"  {lab:8s} {100 * hf(o[corner]) / hf(a[corner]):9.1f} {100 * luma(o[corner]).mean() / luma(a[corner]).mean():12.1f}")
    n = run("night_1920x1080")[0]
    print("  coating   night mean ΔY   dark-area ΔY")
    dark = luma(n) < 0.1
    for co, lab in ((1, "Uncoated"), (2, "Single"), (4, "Modern MC"), (5, "Low Con"), (6, "High Tr")):
        o = run("night_1920x1080", lensProfile=13, lensCoating=co)[1]
        dY = luma(o) - luma(n)
        print(f"  {lab:9s} {float(dY.mean()):+.4f}        {float(dY[dark].mean()):+.4f}")

if "filters" in secs:
    print("== FILTERS x STRENGTHS (Balanced). Per cell: night meanΔY / night median dark ΔY / chart gradient-black ΔY / ms")
    n = load("night_1920x1080")[0]; Ln = luma(n); dark = Ln < 0.08
    c = load("chart_1920x1080")[0]; gb = (slice(None), slice(680, 720), slice(392, 412))   # black end of the grey ramp
    for ft in range(1, 21):
        row = []
        for fs in (1, 2, 3, 4, 5):
            _, o, i = run("night_1920x1080", filterType=ft, filterStrength=fs)
            _, oc, ic = run("chart_1920x1080", filterType=ft, filterStrength=fs)
            assert i["nonfinite"] == 0 and i["oob"] == 0 and ic["nonfinite"] == 0 and ic["oob"] == 0, (ft, fs, i, ic)
            dY = luma(o) - Ln
            gbd = float((luma(oc[gb]) - luma(c[gb])).mean())
            row.append(f"{float(dY.mean()):+.3f}/{float(np.median(dY[dark])):+.3f}/{gbd:+.3f}/{ic['ms'] / 1000:.1f}s")
        print(f"  F{ft:02d} " + "  ".join(row))
    print("  (columns: 1/8, 1/4, 1/2, 1, 2; all nan=0 oob=0)")

if "distinct" in secs:
    print("== PROFILE DISTINCTNESS (from last sweep, 1/4-res effect deltas)")
    S = np.load(SP + "/sweep_chart_1920x1080.npy"); a = load("chart_1920x1080")[0][:, ::4, ::4]
    D = S - a[None]
    n = len(D); M = np.full((n, n), np.inf)
    for i in range(n):
        for j in range(i + 1, n):
            M[i, j] = M[j, i] = float(np.sqrt(((D[i] - D[j]) ** 2).mean()))
    for i in np.argsort(M.min(1))[:8]:
        j = int(np.argmin(M[i])); print(f"  closest pair: {i + 1:2d} vs {j + 1:2d}  rms={M[i, j]:.4f}  (median pair {float(np.median(M[np.isfinite(M)])):.4f})")
