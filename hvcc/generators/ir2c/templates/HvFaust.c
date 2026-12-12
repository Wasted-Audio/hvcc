{%- set dsp = "faust_" ~ id ~ "_dsp" -%}
#include "SignalFaust_{{ id }}.h"

/* ---------------------------------------------------------------------------
   Faust DSP, single precision:
     faust -lang c -single -cn {{ id }} {{ id }}.dsp -o faust_{{ id }}.c
   render.py inlines that output here and gives the DSP struct the tag
   "{{ dsp }}", so the header can forward-declare it.
   --------------------------------------------------------------------------- */

{{ faust_code }}

/* ---------------------------------------------------------------------------
   Heavy signal
   --------------------------------------------------------------------------- */

hv_size_t sFaust_{{ id }}_init(SignalFaust_{{ id }} *o, double samplerate) {
    o->faust = create_{{ id }}_dsp();
    if (o->faust == NULL) {
        return 0;
    }
    init_{{ id }}_dsp(o->faust, (int) samplerate);
    /* Faust keeps its state in its own allocation; nothing to reserve. */
    return 0;
}

void sFaust_{{ id }}_free(SignalFaust_{{ id }} *o) {
    if (o->faust != NULL) {
        destroy_{{ prefix }}_dsp(o->faust);
        o->faust = NULL;
    }
}

/* ---------------------------------------------------------------------------
   void sFaust_{{ id }}_onMessage(SignalFaust_{{ id }} *o, hv_msg *msg) {
       HV_MESSAGE_INIT(msg);
       switch (msg->type) {
       case 0: setParamValue{{ prefix }}_dsp(o->faust, 0,
                   hv_msg_getFloat(msg, 0)); break;
       }
   }
   --------------------------------------------------------------------------- */
