#ifndef _HEAVY_SIGNAL_FAUST_123_H_
#define _HEAVY_SIGNAL_FAUST_123_H_

#include "HvHeavyInternal.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef struct SignalFaust_123 {
    void *faust;
} SignalFaust_123;

hv_size_t sFaust_123_init(SignalFaust_123 *o, double samplerate);

void sFaust_123_free(SignalFaust_123 *o);

void __hv_faust_123_f(SignalFaust_123 *o, hv_bInf_t bIn0, hv_bInf_t bIn1, hv_bOutf_t bOut0, hv_bOutf_t bOut1);

void sFaust_123_onMessage(HeavyContextInterface *_c, SignalFaust_123 *o, int letIn, const HvMessage *m);

#ifdef __cplusplus
} /* extern "C" */
#endif

#endif /* _HEAVY_SIGNAL_FAUST_123_H_ */
