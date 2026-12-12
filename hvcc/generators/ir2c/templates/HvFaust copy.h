#ifndef _HEAVY_SIGNAL_FAUST_{{id}}_H_
#define _HEAVY_SIGNAL_FAUST_{{id}}_H_

#include "HvHeavyInternal.h"


#ifdef __cplusplus
extern "C" {
#endif

typedef struct SignalFaust_{{id}} {
    faust_{{id}}_dsp *faust;
} SignalFaust_{{id}};

hv_size_t sFaust_{{id}}_init(SignalFaust_{{id}} *o, double samplerate);

static inline void __hv_faust_{{id}}_f(SignalFaust_{{id}} *o,
{%- for i in range(num_inputs) %}
    hv_bInf_t bIn{{i}},
{%- endfor %}
{%- for i in range(num_outputs) %}
    hv_bInf_t bOut{{i}}{{ "," if not loop.last }}
{%- endfor %}
) {
{%- for i in range(num_inputs) %}
    float *input{{i}} = &bIn{{i}};
{%- endfor %}
{%- for i in range(num_outputs) %}
    float *output{{i}} = &bOut{{i}};
{%- endfor %}
    computefaust_{{id}}_dsp(o->faust, 1,
{%- for i in range(num_inputs) %}
        &input{{i}},
{%- endfor %}
{%- for i in range(num_outputs) %}
        &output{{i}}{{ "," if not loop.last }}
{%- endfor %}
    );
}

typedef struct MetaGlue {
    void* metaInterface;
    void (*declare)(void*, const char*, const char*);
} MetaGlue;

typedef struct UIGlue {
    void* uiInterface;
    void (*openTabBox)(void*, const char*);
    void (*openHorizontalBox)(void*, const char*);
    void (*openVerticalBox)(void*, const char*);
    void (*closeBox)(void*);
    void (*addButton)(void*, const char*, FAUSTFLOAT*);
    void (*addCheckButton)(void*, const char*, FAUSTFLOAT*);
    void (*addVerticalSlider)(void*, const char*, FAUSTFLOAT*, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT);
    void (*addHorizontalSlider)(void*, const char*, FAUSTFLOAT*, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT);
    void (*addNumEntry)(void*, const char*, FAUSTFLOAT*, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT);
    void (*addHorizontalBargraph)(void*, const char*, FAUSTFLOAT*, FAUSTFLOAT, FAUSTFLOAT);
    void (*addVerticalBargraph)(void*, const char*, FAUSTFLOAT*, FAUSTFLOAT, FAUSTFLOAT);
    void (*declare)(void*, FAUSTFLOAT*, const char*, const char*);
} UIGlue;

// START INTRINSICS
<<includeIntrinsic>>
// END INTRINSICS
// START CLASS CODE
<<includeclass>>
// END CLASS CODE


#ifdef __cplusplus
} // extern "C"
#endif

#endif // _HEAVY_SIGNAL_PAUST_{{id|upper}}_H_
