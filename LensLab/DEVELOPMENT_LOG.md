# GradeLux LensLab: Development Log

Standalone lens-character DCTL. It doesn't depend on, modify or rebuild any other GradeLux product.

## Layout

| Path | Purpose |
|---|---|
| `src/GradeLux_LensLab.dctl` | The live source. This is the only file to encrypt to `.dctle`. |
| `versions/` | Frozen copy of every milestone (`GradeLux_LensLab_vX.Y.Z.dctl`). Never edited. |
| `docs/` | Customer and internal documentation. |
| `dev/` | CPU test harness: C shim, driver and Python tests. Not shipped. |

Versioning: save a copy to `versions/` before any significant change. Git history on the working branch is the second backup.

## Reference review of existing GradeLux tools (HaloLab v19, GlowLab v7)

Read for conventions only. Nothing was copied or changed. What I took from them:

- **Texture signature and reads.** `transform(int p_Width, int p_Height, int p_X, int p_Y, __TEXTURE__ ...)` with integer `_tex2D`. Every coordinate is clamped in code, so reads never depend on the host's address mode.
- **Proven function set.** `_floorf`, `_powf`, `_exp2f`, `_log2f`, `_sqrtf`, `_cosf`, `_sinf`, `__CONSTANT__` tables and `typedef struct` all appear in shipped GradeLux tools. LensLab uses only that family.
- **NaN / range sanitising on reads.** Same idea as `hl_san`. LensLab orders the comparison chain so NaN still maps to 0 if a GPU compiler drops the `v != v` test under fast math (HaloLab's version would fall back to the clamp bound). `llDec` caps code values at 1.25 before `pow` (HaloLab uses 2.0).
- **Exact pass-through.** As in `hl_composite`, the result is applied as an encoded delta on the original code value. Where the optics change nothing, the source comes back bit-exact, including superwhites and negatives.
- **Pixel-relative deterministic sampling.** HaloLab's key lesson: sample offsets move with the pixel, so a moving light keeps an identical halo and nothing twinkles. My first draft used static per-pixel jitter in the broad, streak and ghost gathers. I removed it before the first test (v1.0.0). Every gather is now translation-invariant.
- **Pinpoint suppression.** HaloLab's 2×2 block minimum stops small glints from feeding wide kernels. LensLab uses its own variant: broad rings are sampled at double density (alternating radius) and each highlight sample needs both same-radius neighbours to be bright (v1.1.0; v1.0.0 used a single half-step green read, which left petal rings, see history).
- **Product identity.** Tooltips (`DEFINE_UI_TOOLTIP`), Before / After with Wipe, Quality named Fast / Balanced / Final-style, and an honest STATUS header.

## Key design decisions

1. **Single pass, gather based.** A DCTL can't hold intermediate buffers. Every effect is written as "what light arrives at this output pixel", sampled from the source texture. No companion node is needed.
2. **Optics in linear light.** Every blur and scatter tap is decoded from Gamma 2.4, summed in linear light, then re-encoded once. Nothing changes exposure. Glare and filter haze redistribute light towards a local or global mean, so they don't add it.
3. **One unit system for resolution independence.** 1 U = 0.1% of the half diagonal. Every radius, CA shift and softness is in U, so 1080p, 4K, 8K, vertical, square and scope frames get the same look relative to the frame.
4. **Profiles are data, not code.** 56 rows × 40 parameters (`LENS_T`), 21 × 20 filters (`FILT_T`) and 7 coatings (`COAT_T`). Adding or retuning a profile is a table edit.
5. **Neutral-centred sliders.** Every user control is an offset. Negative scales the profile's own value towards zero. Positive adds on top, so it also works on Neutral Custom. Switching profiles never needs a reset.
6. **Aperture model.** Each aberration class gets its own physically motivated exponent: spherical aberration about N⁻³, coma and edge softness about N⁻², field curvature and longitudinal CA about N⁻¹, mechanical vignetting gone about 2 stops down, lateral CA aperture-independent, plus diffraction ∝ N. Each lens adds its own rate and residual floor, and its tuned aperture is "Lens Default". Apertures wider than the lens's maximum clamp to wide open.
7. **No user-facing brand names.** Profile and filter names are original (GradeLux rule). Inspiration references live only in the internal `docs/Profile_Parameters.txt`.

## Known limitations (by nature of a single-pass 2D DCTL)

- No true depth of field, bokeh shape, focus breathing, perspective or off-screen light sources. Swirl, oval softness and Center Spot are 2D approximations.
- Very long streaks from very small light sources sample sparsely in the far tail, so they can look faintly dotted in Fast. Balanced and Ultra are smooth on test scenes. Extended sources such as lamps, windows and headlights render continuously.
- Large bright areas (windows, sky) with strong anamorphic flare produce wide flare bands. The final streak light has a level-off (1/(1+3Y)), but band height follows the source height by nature.
- Broad scatter drops highlights smaller than its sub-ring spacing (pinpoint gate). Small lights still get the dense near halo from the mid engine, but not the widest glow.
- Every profile's Lens Default aperture is its wide-open aperture in v1.1.0, so "Lens Default" and "Wide Open" give the same result. The option is kept for clarity and future profiles.
- Clipped display-referred whites can't carry scene-referred energy. Scatter uses a gentle near-clip expansion as an artistic estimate.
- Veiling glare uses a fixed 24-point (Balanced) frame grid for the global component. That component can step slightly when a very bright object crosses a grid point.

- Temporal behaviour: every gather is deterministic and pixel-relative. Filter and streak paths are shift-invariant to within 0.0002 (3 px shift test). Lens profiles vary the blur with frame position (as real lenses do), and distortion and ghosts move differently from the scene by design. Right next to extreme highlights this gives local differences up to about 0.13 code for a 3 px move (99th percentile 0.006). This is smooth variation, not noise, but must be checked on real moving footage in Resolve.
- Cost: about 760 texture reads per pixel for a typical spherical profile in Balanced, 1,440 for anamorphic (streaks), up to about 1,700 with a heavy filter and ghosts. Fast is about 45% cheaper, Ultra about 65% dearer. Real GPU frame times are unknown until tested in Resolve.

## Unresolved / needs Resolve testing

See `docs/Testing_Checklist.txt`, section "Requires DaVinci Resolve". In short: compile under Metal, CUDA and OpenCL, combo labels containing `/` and `.`, total UI parameter count (45), GPU frame times, and visual sign-off on real footage.

## Change history

- **v1.0.0.** First complete build: architecture, 55 lens profiles plus Neutral, 20 filters, 7 coatings, all engines, CPU harness.
- **v1.1.0.** Validation fixes. Backup of v1.0.0 kept in `versions/`.
  - Retune (chart sweep showed lifted blacks and grey centre spokes): centre softness ×0.8, edge softness ×0.75, field curvature ×0.75, spherical aberration ×0.55, veiling glare ×0.3. Glare now has a shadow toe.
  - Highlights: sampling cap 16.0 → 1.25 code. A 50× superwhite test light produced dotted rings and beaded streaks.
  - Broad engine rewritten: double-density deterministic rings with alternating radius and a both-neighbour pinpoint gate. Removes petal and concentric-ring artefacts around lights at no extra reads per sample.
  - Streaks: 16/32/48 strata (was 12/24/40), spacing exponent 1.3 (was 1.45), level-off on final streak light. Removes beading; window bands no longer dominate.
  - Ghosts: larger, denser discs (12/7 U, 12/20/32 samples), level-off on ghost light.
  - NaN sanitiser hardened for fast math. Separate wide-range output guard, so deep negatives and superwhites still pass through the delta composite exactly.
  - Bug: the energy-removal floor `max(img - rem, 0.6*img)` scaled negative values by 0.6 even with nothing removed. Rewritten to remove at most 40% of a pixel's positive light and never touch negatives (found by the negative pass-through test).
  - Glint-only streak gathers (Sparkle Glass, Pearl, Black Pearl) gather only 5 short lengths with half the strata: 35% faster, visually identical.
  - Coating glare ratio raised to the power 1.5, so the coating choice reads clearly. The glare shadow toe still protects blacks.
  - Profiles 15, 47 and 49 separated from near-duplicates (distinctness check).
  - Comment numbering of engines aligned; STATUS header added.
