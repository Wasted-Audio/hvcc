#include "faust_{{ id }}.h"
#include "HvFaust_{{ id }}.h"


hv_size_t sFaust_{{ id }}_init(SignalFaust_{{ id }} *o, double samplerate) {
    o->faust = newfst_{{ id }}_dsp();
    if (o->faust == NULL) {
        return 0;
    }
    initfst_{{ id }}_dsp((fst_{{id}}_dsp *) o->faust, (int) samplerate);
    return (hv_size_t) sizeof(fst_{{ id }}_dsp);
}

void sFaust_{{ id }}_free(SignalFaust_{{ id }} *o) {
    if (o->faust != NULL) {
        deletefst_{{ id }}_dsp((fst_{{id}}_dsp *) o->faust);
        o->faust = NULL;
    }
}

{%- set args = ["SignalFaust_" ~ id ~ " *o"] %}
{%- for i in range(num_inputs) %}
    {%- set _ = args.append("hv_bInf_t bIn" ~ i) -%}
{%- endfor %}
{%- for i in range(num_outputs) %}
    {%- set _ = args.append("hv_bOutf_t bOut" ~ i) -%}
{%- endfor %}

void __hv_faust_{{ id }}_f({{ args | join(", ")}}) {
{%- for i in range(num_inputs) %}
    /* One call per block: Heavy passes SIMD, Faust takes float per channel. */
    float in{{ i }}[HV_N_SIMD];
    hv_memcpy(in{{ i }}, &bIn{{ i }}, sizeof(in{{ i }}));
{%- endfor %}
{%- for i in range(num_outputs) %}
    float out{{ i }}[HV_N_SIMD];
{%- endfor %}
{%- if num_inputs > 0 %}
    float *inputs[{{ num_inputs }}] = { {%- for i in range(num_inputs) %} in{{ i }}{{ "," if not loop.last }} {%- endfor %} };
{%- endif %}
{%- if num_outputs > 0 %}
    float *outputs[{{ num_outputs }}] = { {%- for i in range(num_outputs) %} out{{ i }}{{ "," if not loop.last }} {%- endfor %} };
{%- endif %}

    computefst_{{ id }}_dsp((fst_{{id}}_dsp *) o->faust, HV_N_SIMD, {{ "inputs" if num_inputs > 0 else "NULL" }}, {{ "outputs" if num_outputs > 0 else "NULL" }});
{%- for i in range(num_outputs) %}
    hv_memcpy(bOut{{ i }}, out{{ i }}, sizeof(out{{ i }}));
{%- endfor %}
}

void sFaust_{{ id }}_onMessage(HeavyContextInterface *_c, SignalFaust_{{ id }} *o, int letIn, const HvMessage *m) {
}
