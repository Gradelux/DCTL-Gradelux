"""Generate docs/Profile_Parameters.txt (INTERNAL) from the live DCTL tables."""
import os
from tables import lenses, filters, LCOLS, FCOLS
INSP = ["(none: neutral base)",
 "Cooke Speed Panchro (vintage series)", "Cooke S4/i", "Cooke S7/i (full frame)", "Canon K35", "Canon CN-E primes",
 "Zeiss Super Speed (MkII/III)", "Zeiss Standard Speed", "Zeiss Ultra Prime", "Zeiss Master Prime", "Zeiss Supreme Prime",
 "Bausch & Lomb Super Baltar", "Kowa Cine Prominar (spherical)", "LOMO Super Speed / OKC", "Leitz Summilux-C", "Leitz Summicron-C",
 "ARRI Signature Prime", "Angenieux Optimo zooms", "Panavision Primo", "Panavision H-Series", "TLS rehoused Canon FD",
 "Panavision C-Series", "Panavision G-Series", "Panavision T-Series", "Kowa Anamorphic (2x)", "LOMO Round Front anamorphic",
 "LOMO Square Front anamorphic", "Cooke Anamorphic/i", "ARRI/Zeiss Master Anamorphic", "Atlas Orion", "Hawk V-Lite",
 "Canon FD 50mm f/1.4", "Canon FD 55mm f/1.2", "Canon FD 35mm f/2", "Canon FD 85mm f/1.2", "Contax Zeiss Planar 50mm f/1.4",
 "Contax Zeiss Planar 85mm f/1.4", "Contax Zeiss Distagon 35mm f/1.4", "Contax Zeiss Sonnar 135mm f/2.8", "Leica Summilux-M 50mm f/1.4",
 "Leica Summicron-M 35mm f/2", "Leica Noctilux 50mm f/1.0", "Leica Elmarit-M 28mm f/2.8", "Helios 44-2 58mm f/2", "Helios 40-2 85mm f/1.5",
 "Jupiter-9 85mm f/2", "Asahi Super Takumar 50mm f/1.4", "Nikon Nikkor AI-S 50mm f/1.4", "Nikon Nikkor AI-S 35mm f/2", "Olympus OM Zuiko 50mm f/1.4",
 "Minolta Rokkor 58mm f/1.2", "Minolta Rokkor 85mm f/1.7", "Petzval-type 85mm (modern reissue)", "Meyer Trioplan 100mm f/2.8", "Pentacon 50mm f/1.8 (zebra)",
 "Voigtlander Nokton 50mm f/1.2"]
FINSP = ["(none)", "Tiffen Black Pro-Mist", "Tiffen Pro-Mist (white)", "Tiffen Black Satin", "Tiffen Glimmerglass", "Tiffen Hollywood Black Magic",
 "Tiffen Black Diffusion/FX", "Tiffen Digital Diffusion/FX", "Tiffen Soft/FX", "Tiffen Soft Contrast / Ultra Contrast", "Tiffen Pearlescent",
 "Tiffen Black Pearlescent", "Schneider CineBloom", "Generic black mist (Hollywood Black Magic / mist family)", "Generic white mist", "Tiffen Black Pro-Mist (clear / no-black-dot style)",
 "Radiant Soft style edge diffusion", "Dream / heavy fog-mist style", "Center-spot (clear centre) diffuser", "Anamorphic blue streak filter", "Gold / amber streak filter"]
CAT = lambda i: "Neutral" if i == 0 else ("Cinema spherical" if i <= 20 else ("Anamorphic" if i <= 30 else "Vintage stills"))
LEG = {"fmax":"widest aperture (T/f)","fdef":"tuned 'Lens Default' aperture","fnat":"native focal (mm)","fmt":"format half-diagonal (mm)","coat":"native coating index",
"sq":"anamorphic squeeze","sc":"centre softness (U)","se":"edge softness (U)","sp":"edge falloff power","fc":"field-curvature softness (U)","fcr":"field-curvature ring radius",
"ast":"astigmatism (radial/tangential split)","sw":"swirl (tangential) softness","swr":"swirl start radius","mic":"microcontrast offset","cr":"centre crispness",
"sa":"spherical-aberration halo","sar":"SA halo radius","k1":"radial distortion k1 (+ barrel)","k2":"radial distortion k2","kx":"cylindrical (anamorphic) bow",
"mu":"mustache term","dec":"decentering","caR":"lateral CA red","caB":"lateral CA blue","caL":"longitudinal CA","pf":"purple fringing",
"dif":"highlight diffusion","difr":"diffusion radius","glr":"veiling glare","gho":"ghost amount","stk":"streak amount","stl":"streak length","fcol":"flare colour preset",
"trw":"transmission warmth","trg":"transmission green/magenta","vig":"mechanical vignetting amount (gone about 2 stops down)","pup":"natural (cos^4-type) falloff factor","apr":"aperture response rate (how fast aberrations clear when stopped down)","thr":"highlight threshold offset (encoded)"}
out = []
w = out.append
w("GRADELUX LENSLAB - PROFILE PARAMETERS (INTERNAL - DO NOT DISTRIBUTE)")
w("=" * 70)
w("")
w("Generated from the LENS_T / FILT_T tables in src/GradeLux_LensLab.dctl by")
w("dev/gen_params.py. Regenerate after any table edit; never edit by hand.")
w("")
w("Inspiration references are for internal tuning only. They must never")
w("appear in the UI, customer documentation or marketing. GradeLux is not")
w("affiliated with any lens or filter manufacturer.")
w("")
w("HOW THE VALUES WERE SET (honest status)")
w("- Researched: general traits that are widely published and well known for")
w("  each lens family: max aperture, focal length, format, anamorphic squeeze,")
w("  coating era, broad tendencies (e.g. warm vs neutral rendering, swirl,")
w("  oval bokeh, blue streaks, strong vs weak vignetting, barrel vs mustache")
w("  distortion direction).")
w("- Artistic: every numeric magnitude. No lens was measured (no MTF, PSF,")
w("  distortion or flare captures). Magnitudes were tuned by eye on synthetic")
w("  charts and night/portrait scenes so profiles are distinct, tasteful and")
w("  ordered sensibly relative to each other. Treat every value as a look")
w("  estimate, not as measured data.")
w("- v1.1.0 retune multipliers applied on top of v1.0.0 values: centre")
w("  softness x0.8, edge softness x0.75, field curvature x0.75, spherical")
w("  aberration x0.55, veiling glare x0.3 (v1.0.0 table kept in versions/).")
w("")
w("COLUMN LEGEND (1 U = 0.1% of the frame half diagonal)")
for k in LCOLS: w(f"  {k:5s} {LEG[k]}")
w("")
w("LENS PROFILES")
w("-" * 70)
for i, (name, v) in enumerate(lenses()):
    d = dict(zip(LCOLS, v))
    w(f"{i:02d} {name}   [{CAT(i)}]")
    w(f"   Inspired by : {INSP[i]}")
    w(f"   Basics      : T{d['fmax']:g} max, default T{d['fdef']:g}, {d['fnat']:g}mm, coat {int(d['coat'])}, squeeze {d['sq']:g}x")
    keys = [k for k in LCOLS[6:]]
    for j in range(0, len(keys), 9):
        w("   " + "  ".join(f"{k}={d[k]:g}" for k in keys[j:j+9]))
    w("")
w("FILTER PROFILES (values at strength 1; Off/1/8/1/4/1/2/1/2 scale = 0/.22/.38/.62/1/1.55)")
w("-" * 70)
w("Columns: " + " ".join(FCOLS))
for i, (name, v) in enumerate(filters()):
    w(f"{i:02d} {name}")
    w(f"   Inspired by : {FINSP[i]}")
    w("   " + "  ".join(f"{k}={x:g}" for k, x in zip(FCOLS, v)))
    w("")
open(os.path.join(os.path.dirname(__file__), "..", "docs", "Profile_Parameters.txt"), "w").write("\n".join(out) + "\n")
print(len(out), "lines")
