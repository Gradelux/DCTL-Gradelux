from ll import *
import sys
names = ["Neutral","Heritage","WarmStudio","WarmLF","Seventies","CleanModern","FastEighties","StdVintage","CineNeutral","Precision","PrecisionLF","GoldenAge","EasternVintage","WildVintage","RefinedFast","Refined","GentleLF","Zoom","StudioClassic","VintageLF","Rehoused","AnaSeventies","AnaControlled","AnaModern","AnaEastern","AnaRound","AnaSquare","AnaOrganic","AnaPrecision","AnaCharacter","AnaSoftLite","S50Classic","S55Glow","S35Warm","S85Portrait","S50Crisp","S85Crisp","S35WideFast","S135Tele","S50Refined","S35Refined","S50Night","S28Compact","S58Swirl","S85Swirl","S85Soft","S50Amber","S50Neutral","S35Neutral","S50Compact","S58Silk","S85Warm","S85Brass","S100Bubble","S50Zebra","S50ModernFast"]
img = sys.argv[1] if len(sys.argv) > 1 else "chart_1920x1080"
os.makedirs(SP + "/sweep", exist_ok=True)
res = {}
for lp in range(1, 56):
    a, o, i = run(img, lensProfile=lp)
    la, lo = luma(a), luma(o)
    h, w = la.shape
    cen = (slice(h//2-40, h//2+40), slice(w//2-40, w//2+40))
    d = np.abs(o - a)
    res[lp] = o
    print(f"{lp:2d} {names[lp]:14s} ms={i['ms']:7.0f} nan={i['nonfinite']} oob={i['oob']} meanΔY={float((lo-la).mean()):+.4f} centreΔY={float((lo[cen]-la[cen]).mean()):+.4f} maxΔ={float(d.max()):.3f} min={float(o.min()):+.3f} max={float(o.max()):.2f}")
    png(o, f"{SP}/sweep/{img.split('_')[0]}_{lp:02d}_{names[lp]}.png", 0.5)
np.save(SP + f"/sweep_{img}.npy", np.stack([res[k] for k in sorted(res)])[:, :, ::4, ::4])
