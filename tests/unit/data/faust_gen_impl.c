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

void __hv_faust_123_f(SignalFaust_123 *o, hv_bInf_t bIn0, hv_bInf_t bIn1, hv_bOutf_t bOut0, hv_bOutf_t bOut1) {
    /* One call per block: Heavy passes SIMD, Faust takes float per channel. */
    float in0[HV_N_SIMD];
    hv_memcpy(in0, &bIn0, sizeof(in0));
    /* One call per block: Heavy passes SIMD, Faust takes float per channel. */
    float in1[HV_N_SIMD];
    hv_memcpy(in1, &bIn1, sizeof(in1));
    float out0[HV_N_SIMD];
    float out1[HV_N_SIMD];
    float *inputs[2] = { in0, in1 };
    float *outputs[2] = { out0, out1 };

    computefst_123_dsp((fst_123_dsp *) o->faust, HV_N_SIMD, inputs, outputs);
    hv_memcpy(bOut0, out0, sizeof(out0));
    hv_memcpy(bOut1, out1, sizeof(out1));
}

void sFaust_123_onMessage(HeavyContextInterface *_c, SignalFaust_123 *o, int letIn, const HvMessage *m) {
}
