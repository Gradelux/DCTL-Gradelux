#define _POSIX_C_SOURCE 199309L
/* Runs GradeLux_LensLab.dctl over a raw float RGB image.
   usage: driver in.raw W H out.raw [name=value ...]   (planar RGB float32) */
#include "dctl_shim.h"
#include <stdio.h>
#include <string.h>
#include <time.h>
long g_oob = 0;
#ifdef LL_COUNT
long g_reads = 0;
#endif
#include "../src/GradeLux_LensLab.dctl"
typedef struct { const char* n; float* f; int* i; } P;
#define PF(x) {#x, &x, 0}
#define PI(x) {#x, 0, &x}
static P params[] = {
 PI(lensProfile), PF(lensStrength), PI(apertureChar), PI(focalChar), PI(lensCoating), PI(filterType), PI(filterStrength),
 PF(filterMix), PF(globalMix), PI(qualityMode), PF(opticalSoftness), PF(centerSharpness), PF(microcontrast), PF(edgeSoftness),
 PF(fieldCurvature), PF(sphericalAb), PF(swirlAmt), PF(chromaticAb), PF(purpleFringe), PF(distortionAmt), PI(anaCharacter),
 PF(anaStrength), PF(diffusionAmt), PF(diffusionRadius), PF(hlThreshold), PF(veilingGlare), PF(flareIntensity), PF(flareLength),
 PF(flareWidth), PI(flareColor), PI(flareDirection), PF(ghostAmt), PF(vignetteAmt), PF(vignetteRadius), PF(vignetteSoftness),
 PF(centerX), PF(centerY), PF(compZoom), PI(autoComp), PF(tiltShift), PF(prismSep), PF(diffDirection), PF(lensAsymmetry),
 PI(beforeAfter), PF(wipePos)
};
int main(int argc, char** argv) {
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    int W = atoi(argv[2]), H = atoi(argv[3]);
    size_t n = (size_t)W * H;
    float* in = (float*)malloc(n * 3 * sizeof(float));
    FILE* f = fopen(argv[1], "rb"); if (!f || fread(in, sizeof(float), n * 3, f) != n * 3) { fprintf(stderr, "read fail\n"); return 1; } fclose(f);
    for (int a = 5; a < argc; a++) {
        char* eq = strchr(argv[a], '='); if (!eq) continue; *eq = 0;
        int found = 0;
        for (size_t k = 0; k < sizeof(params) / sizeof(params[0]); k++) if (!strcmp(params[k].n, argv[a])) {
            if (params[k].f) *params[k].f = (float)atof(eq + 1); else *params[k].i = atoi(eq + 1); found = 1; }
        if (!found) { fprintf(stderr, "unknown param %s\n", argv[a]); return 2; }
    }
    TexImpl tr = { in, W, H }, tg = { in + n, W, H }, tb = { in + 2 * n, W, H };
    float* out = (float*)malloc(n * 3 * sizeof(float));
    struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    #pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        float3 o = transform(W, H, x, y, &tr, &tg, &tb);
        size_t i = (size_t)y * W + x; out[i] = o.x; out[n + i] = o.y; out[2 * n + i] = o.z;
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    long bad = 0; for (size_t i = 0; i < n * 3; i++) if (!isfinite(out[i])) bad++;
    f = fopen(argv[4], "wb"); fwrite(out, sizeof(float), n * 3, f); fclose(f);
#ifdef LL_COUNT
    fprintf(stderr, "reads/pixel %.1f\n", (double)g_reads / ((double)W * (double)H));
#endif
    printf("{\"ms\": %.1f, \"nonfinite\": %ld, \"oob\": %ld}\n", (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6, bad, g_oob);
    return 0;
}
