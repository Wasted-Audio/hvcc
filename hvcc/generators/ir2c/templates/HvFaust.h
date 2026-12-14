#ifndef _HEAVY_SIGNAL_FAUST_{{id|upper}}_H_
#define _HEAVY_SIGNAL_FAUST_{{id|upper}}_H_

#include "HvHeavyInternal.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef struct SignalFaust_{{ id }} {
    void *faust;
} SignalFaust_{{ id }};

hv_size_t sFaust_{{ id }}_init(SignalFaust_{{ id }} *o, double samplerate);

void sFaust_{{ id }}_free(SignalFaust_{{ id }} *o);

void __hv_faust_{{ id }}_f(
    SignalFaust_{{ id }} *o
{%- for i in range(num_inputs) %},
    hv_bInf_t bIn{{ i }}
{%- endfor %}
{%- for i in range(num_outputs) %},
    hv_bOutf_t bOut{{ i }}
{%- endfor %});

void sFaust_{{ id }}_onMessage(HeavyContextInterface *_c, SignalFaust_{{ id }} *o, int letIn, const HvMessage *m);

#ifdef __cplusplus
} /* extern "C" */
#endif

#endif /* _HEAVY_SIGNAL_FAUST_{{id|upper}}_H_ */
