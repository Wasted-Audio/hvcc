#ifndef _HEAVY_SIGNAL_FAUST_{{id}}_H_
#define _HEAVY_SIGNAL_FAUST_{{id}}_H_

#include "HvHeavyInternal.h"
#include "faustcode.h"


#ifdef __cplusplus
extern "C" {
#endif

typedef struct SignalFaust {
    mydsp *faust;
} SignalFaust;

hv_size_t sFaust_{{id}}_init(SignalFaust *o, double samplerate);

static inline void __hv_faust_{{id}}_f(SignalFaust *o, hv_bInf_t bIn, hv_bOutf_t bOut) {
    float *input = &bIn;
    float *output = bOut;
    computemydsp(o->faust, 1, &input, &output);
}

#ifdef __cplusplus
} // extern "C"
#endif

#endif // _HEAVY_SIGNAL_PAUST_{{id}}_H_
