{%- set guard = ("_HEAVY_SIGNAL_FAUST_" ~ id ~ "_H_") | upper -%}
{%- set dsp = "faust_" ~ id ~ "_dsp" -%}
#ifndef {{ guard }}
#define {{ guard }}

#include "HvHeavyInternal.h"

#ifdef __cplusplus
extern "C" {
#endif

{% if dsp != "void" %}
/* Defined in SignalFaust_{{ id }}.c; only the pointer shape is needed here. */
typedef struct {{ dsp }} {{ dsp }};
{% endif %}

typedef struct SignalFaust_{{ id }} {
    {{ dsp }} *faust;
} SignalFaust_{{ id }};

/* Returns the bytes to reserve in the Heavy context; 0, Faust owns its state. */
hv_size_t sFaust_{{ id }}_init(SignalFaust_{{ id }} *o, double samplerate);

void sFaust_{{ id }}_free(SignalFaust_{{ id }} *o);

void __hv_faust_{{ id }}_f(
    SignalFaust_{{ id }} *o
{%- for i in range(num_inputs) %},
    hv_bInf_t bIn{{ i }}
{%- endfor %}
{%- for i in range(num_outputs) %},
    hv_bOutf_t bOut{{ i }}
{%- endfor %}) {
{% for i in range(num_inputs) %}
    /* One call per block: Heavy passes SIMD, Faust takes float per channel. */
    float in{{ i }}[HV_N_SIMD];
    hv_memcpy(in{{ i }}, &bIn{{ i }}, sizeof(in{{ i }}));
{% endfor %}
{% for i in range(num_outputs) %}
    float out{{ i }}[HV_N_SIMD];
{% endfor %}
{% if num_inputs > 0 %}
    float *inputs[{{ num_inputs }}] = {
{%- for i in range(num_inputs) %}
        in{{ i }}{{ "," if not loop.last }}
{%- endfor %} };
{% endif %}
{% if num_outputs > 0 %}
    float *outputs[{{ num_outputs }}] = {
{%- for i in range(num_outputs) %}
        out{{ i }}{{ "," if not loop.last }}
{%- endfor %} };
{% endif %}

    compute{{ prefix }}_dsp(o->faust, HV_N_SIMD,
        {{ "inputs" if num_inputs > 0 else "NULL" }},
        {{ "outputs" if num_outputs > 0 else "NULL" }});
{% for i in range(num_outputs) %}
    hv_memcpy(bOut{{ i }}, out{{ i }}, sizeof(out{{ i }}));
{% endfor %}
}


/* Control messages, added when the patch exposes parameters:
void sFaust_{{ id }}_onMessage(SignalFaust_{{ id }} *o, hv_msg *msg);
*/

#ifdef __cplusplus
} /* extern "C" */
#endif

#endif /* {{ guard }} */
