{{copyright}}

#include "Heavy_{{name}}.h"
#include "{{class_name}}.hpp"
#include "DistrhoPluginUtils.hpp"
#include <string>
#include <set>
{% if meta.denormals is sameas false %}
#include "extra/ScopedDenormalDisable.hpp"
{% endif %}


#define HV_HASH_NOTEIN          0x67E37CA3
#define HV_HASH_CTLIN           0x41BE0f9C
#define HV_HASH_POLYTOUCHIN     0xBC530F59
#define HV_HASH_PGMIN           0x2E1EA03D
#define HV_HASH_TOUCHIN         0x553925BD
#define HV_HASH_BENDIN          0x3083F0F7
#define HV_HASH_MIDIIN          0x149631bE
#define HV_HASH_MIDIREALTIMEIN  0x6FFF0BCF

#define HV_HASH_NOTEOUT         0xD1D4AC2
#define HV_HASH_CTLOUT          0xE5e2A040
#define HV_HASH_POLYTOUCHOUT    0xD5ACA9D1
#define HV_HASH_PGMOUT          0x8753E39E
#define HV_HASH_TOUCHOUT        0x476D4387
#define HV_HASH_BENDOUT         0xE8458013
#define HV_HASH_MIDIOUT         0x6511DE55
#define HV_HASH_MIDIOUTPORT     0x165707E4

#define MIDI_RT_CLOCK           0xF8
#define MIDI_RT_START           0xFA
#define MIDI_RT_CONTINUE        0xFB
#define MIDI_RT_STOP            0xFC
#define MIDI_RT_ACTIVESENSE     0xFE
#define MIDI_RT_RESET           0xFF

#define HV_HASH_DPF_BPM         0xDF8C2721

#define HV_HASH_SND_WRITE       0x74140F5F
#define HV_HASH_SND_READ        0xEB5BD581
#define HV_HASH_SND_READ_RES    0x280AFD69

// midi realtime messages
std::set<int> mrtSet {
  MIDI_RT_CLOCK,
  MIDI_RT_START,
  MIDI_RT_CONTINUE,
  MIDI_RT_STOP,
  MIDI_RT_RESET
};


START_NAMESPACE_DISTRHO


// -------------------------------------------------------------------
// Heavy Send and Print hooks

static void hvSendHookFunc(HeavyContextInterface *c, const char *sendName, uint32_t sendHash, const HvMessage *m)
{
  {{class_name}}* plugin = ({{class_name}}*)c->getUserData();
  if (plugin != nullptr)
  {
    plugin->setOutputParameter(sendHash, m);
    switch (sendHash)
    {
      case HV_HASH_SND_WRITE:
      case HV_HASH_SND_READ:
      case HV_HASH_SND_READ_RES:
        plugin->sndFileOperator(sendHash, m);
        break;
    }
{%- if meta.midi_output is sameas true %}
#if DISTRHO_PLUGIN_WANT_MIDI_OUTPUT
    plugin->handleMidiSend(sendHash, m);
#endif
{% endif %}
  }
}

static void hvPrintHookFunc(HeavyContextInterface *c, const char *printLabel, const char *msgString, const HvMessage *m)
{
  char buf[64];
  char* dst = buf;
  int len = strnlen(printLabel, 48);
  dst = strncpy(dst, printLabel, len);
  dst = strcpy(dst, " ");
  dst = strncpy(dst, msgString, 63-len);
  printf("> %s \n", buf);
}

// -------------------------------------------------------------------
// Main DPF plugin class

{{class_name}}::{{class_name}}()
 : Plugin(HV_DPF_NUM_PARAMETER, 0, 0)
{
  {% for k, v in receivers + events + senders + out_events -%}
    {%- if v.attributes %}
  _parameters[{{loop.index-1}}] = {{v.attributes.default}}f;
    {%- else %}
  _parameters[{{loop.index-1}}] = 0.0f;
    {%- endif %}
  {%- endfor %}

  _context = hv_{{name}}_new_with_options(getSampleRate(), {{pool_sizes_kb.internal}}, {{pool_sizes_kb.inputQueue}}, {{pool_sizes_kb.outputQueue}});
  _context->setUserData(this);
  _context->setSendHook(&hvSendHookFunc);
  _context->setPrintHook(&hvPrintHookFunc);

  {% if receivers|length > 0 %}
  // ensure that the new context has the current parameters
  for (int i = 0; i < HV_DPF_NUM_PARAMETER; ++i) {
    setParameterValue(i, _parameters[i]);
  }
  {%- endif %}
}

{{class_name}}::~{{class_name}}() {
  hv_{{name}}_free(_context);
}

{%- if meta.port_groups != None %}
{% include 'portGroups.cpp' %}
{%- endif %}

void {{class_name}}::initParameter(uint32_t index, Parameter& parameter)
{
  {%- if (receivers|length > 0) or (events|length > 0) or (senders|length > 0) or (out_events|length > 0) -%}
  // initialise parameters with defaults
  switch (index)
  {
    {% for k, v in receivers + events + senders + out_events %}
{% include 'initParameter.cpp' %}
    {% endfor -%}
  }
  {% endif %}
}

// -------------------------------------------------------------------
// Internal data

float {{class_name}}::getParameterValue(uint32_t index) const
{
  {%- if (receivers|length > 0) or (events|length > 0) or (senders|length > 0) or (out_events|length > 0) %}
  return _parameters[index];
  {% else %}
  return 0.0f;
  {%- endif %}
}

void {{class_name}}::setParameterValue(uint32_t index, float value)
{
  {%- if (receivers|length > 0) or (events|length > 0) %}
  switch (index) {
    {%- for k, v  in receivers + events %}
    case {{loop.index-1}}: {
      {%- if v.extern == "event" %}
      if (value == 1)
        _context->sendBangToReceiver(Heavy_{{name}}::Event::In::{{k|upper}});
      {%- else %}
      _context->sendFloatToReceiver(
        Heavy_{{name}}::Parameter::In::{{k|upper}},
        value);
      {%- endif %}
      break;
    }
    {% endfor %}
    default: return;
  }
  _parameters[index] = value;
  {% else %}
  // nothing to do
  {%- endif %}
}

{%- if out_events|length > 0 %}
void {{class_name}}::setOutputEvent(uint32_t id)
{
  OutputEvent& p = outputEvents[id];
  p.id = id;
  p.holdSamples = (uint32_t)(getSampleRate() * 0.05f); // ~50 ms hold
  _parameters[id] = 1.0f;
}
{%- endif %}

void {{class_name}}::setOutputParameter(uint32_t sendHash, const HvMessage *m)
{
  {%- if (senders|length > 0) or (out_events|length > 0) %}
  switch (sendHash) {
    {% for k, v in senders + out_events -%}
    case {{v.hash}}: // {{v.display}}
      {%- if v.extern == "event" %}
      setOutputEvent(param{{v.display}});
      {%- else %}
      _parameters[param{{v.display}}] = hv_msg_getFloat(m, 0);
      {%- endif %}
      break;
    {% endfor %}
  }
  {%- endif %}
}

{% include 'sndFileOperator.cpp' %}

// -------------------------------------------------------------------
// Process

// void {{class_name}}::activate()
// {

// }

// void {{class_name}}::deactivate()
// {

// }

{%- if meta.midi_input is sameas true %}
#if DISTRHO_PLUGIN_WANT_MIDI_INPUT
{% include 'midiInput.cpp' %}
#endif
{% endif %}

{%- if meta.midi_output is sameas true %}
#if DISTRHO_PLUGIN_WANT_MIDI_OUTPUT
{% include 'midiOutput.cpp' %}
#endif
{% endif %}

{% include 'hostTransportEvents.cpp' %}


// -------------------------------------------------------------------
// DPF Plugin run() loop

#if DISTRHO_PLUGIN_WANT_MIDI_INPUT
void {{class_name}}::run(const float** inputs, float** outputs, uint32_t frames, const MidiEvent* midiEvents, uint32_t midiEventCount)
{
  handleMidiInput(frames, midiEvents, midiEventCount);
#else
void {{class_name}}::run(const float** inputs, float** outputs, uint32_t frames)
{
#endif

{%- if out_events|length > 0 %}
  for (auto& p : outputEvents)
  {
    if (p.holdSamples > 0)
    {
      if (p.holdSamples > frames) p.holdSamples -= frames;
      else { p.holdSamples = 0; _parameters[p.id] = 0.0f; }
    }
  }
{%- endif %}

  hostTransportEvents(frames);
{% if meta.denormals is sameas false %}
  const ScopedDenormalDisable sdd;
{% endif %}
  const TimePosition& timePos(getTimePosition());
  if (timePos.bbt.valid)
    _context->sendMessageToReceiverV(HV_HASH_DPF_BPM, 0, "f", timePos.bbt.beatsPerMinute);

  _context->process((float**)inputs, outputs, frames);
}

// -------------------------------------------------------------------
// Callbacks

void {{class_name}}::sampleRateChanged(double newSampleRate)
{
  hv_{{name}}_free(_context);

  _context = hv_{{name}}_new_with_options(getSampleRate(), {{pool_sizes_kb.internal}}, {{pool_sizes_kb.inputQueue}}, {{pool_sizes_kb.outputQueue}});
  _context->setUserData(this);
  _context->setSendHook(&hvSendHookFunc);
  _context->setPrintHook(&hvPrintHookFunc);

  {% if receivers|length > 0 -%}
  // ensure that the new context has the current parameters
  for (int i = 0; i < HV_DPF_NUM_PARAMETER; ++i) {
    setParameterValue(i, _parameters[i]);
  }
  {%- endif %}
}


// -----------------------------------------------------------------------
/* Plugin entry point, called by DPF to create a new plugin instance. */

Plugin* createPlugin()
{
    return new {{class_name}}();
}

// -----------------------------------------------------------------------

END_NAMESPACE_DISTRHO
