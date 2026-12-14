#include "HvFaust_{{ id }}.h"

hv_size_t sFaust_{{ id }}_init(SignalFaust_{{ id }} *o, double samplerate) {
    o->faust = newfst_{{ id }}_dsp();
    if (o->faust == NULL) {
        return 0;
    }
    initfst_{{ id }}_dsp(o->faust, (int) samplerate);
    return (hv_size_t) sizeof(fst_{{ id }}_dsp);
}

void sFaust_{{ id }}_free(SignalFaust_{{ id }} *o) {
    if (o->faust != NULL) {
        deletefst_{{ id }}_dsp(o->faust);
        o->faust = NULL;
    }
}

void sFaust_{{ id }}_onMessage(HeavyContextInterface *_c, SignalFaust_{{ id }} *o, int letIn, const HvMessage *m) {
}
