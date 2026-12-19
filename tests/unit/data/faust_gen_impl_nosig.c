#include "faust_123.h"
#include "HvFaust_123.h"


hv_size_t sFaust_123_init(SignalFaust_123 *o, double samplerate) {
    o->faust = newfst_123_dsp();
    if (o->faust == NULL) {
        return 0;
    }
    initfst_123_dsp((fst_123_dsp *) o->faust, (int) samplerate);
    return (hv_size_t) sizeof(fst_123_dsp);
}

void sFaust_123_free(SignalFaust_123 *o) {
    if (o->faust != NULL) {
        deletefst_123_dsp((fst_123_dsp *) o->faust);
        o->faust = NULL;
    }
}

void __hv_faust_123_f(SignalFaust_123 *o) {

    computefst_123_dsp((fst_123_dsp *) o->faust, HV_N_SIMD, NULL, NULL);
}

void sFaust_123_onMessage(HeavyContextInterface *_c, SignalFaust_123 *o, int letIn, const HvMessage *m) {
}
