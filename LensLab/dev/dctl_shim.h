/* Host shim: compiles a Resolve texture DCTL as plain C/C++ for CPU testing.
   Mirrors the DCTL dialect only as far as LensLab needs it. */
#include <math.h>
#include <stdlib.h>
typedef struct { float x, y, z; } float3;
static inline float3 make_float3(float a, float b, float c) { float3 r; r.x = a; r.y = b; r.z = c; return r; }
typedef struct { const float* d; int w, h; } TexImpl;
extern long g_oob;
#ifdef LL_COUNT
extern long g_reads;
#endif
static inline float _tex2D(const TexImpl* t, int x, int y) {
#ifdef LL_COUNT
    g_reads++;
#endif
    if (x < 0 || y < 0 || x >= t->w || y >= t->h) { g_oob++; x = x < 0 ? 0 : (x >= t->w ? t->w - 1 : x); y = y < 0 ? 0 : (y >= t->h ? t->h - 1 : y); }
    return t->d[(size_t)y * t->w + x];
}
#define __TEXTURE__ const TexImpl*
#define __DEVICE__ static inline
#define __CONSTANT__ static const
#define _powf powf
#define _expf expf
#define _exp2f exp2f
#define _logf logf
#define _log2f log2f
#define _sqrtf sqrtf
#define _fabs fabsf
#define _floorf floorf
#define _cosf cosf
#define _sinf sinf
#define _fminf fminf
#define _fmaxf fmaxf
#define _clampf(x,a,b) fminf(fmaxf((x),(a)),(b))
#define DEFINE_UI_TOOLTIP(...)
#define DEFINE_UI_PARAMS(name, label, type, ...) UI_##type(name, __VA_ARGS__)
#define UI_DCTLUI_SLIDER_FLOAT(name, def, mn, mx, st) float name = def;
#define UI_DCTLUI_COMBO_BOX(name, def, ...) int name = def;
#define UI_DCTLUI_CHECK_BOX(name, def) int name = def;
