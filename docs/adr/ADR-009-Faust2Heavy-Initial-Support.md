# ADR-009: Faust2Heavy Initial Support

Date: 2026-11-29

Issues:

- https://github.com/Wasted-Audio/hvcc/issues/482
- https://github.com/Wasted-Audio/hvcc/issues/483

## Context

We want to support `faustgen2~` object. For this we need to allow the usage of it in Pd patches and then create a Heavy Graph implementation. After this the graph needs to be converted to an Intermediate Representation that can be forwarded to the `ir2c` stage. The `ir2c` stage does not implement the object yet. A patch containing `faustgen2~` converts to HeavyLang and HeavyIR, and then ir2c reports `Object type "__faustgen2~" is not yet implemented in the C generation stage.` No C output is written.

## Decision

We will extend `pd2hv` and `hv2ir` compiler stages to allow the use of `faustgen2~` objects. In `pd2hv` a new `PdFaustObject` is created that validates the object arguments and correctly constructs connection types and number of i/o-lets. The first i/o-let will always be for control messages. All other i/o-lets are for signals only.

When Faust DSP patch is supplied as the first (and only) argument we check that the file exists. Either as an absolute path or as one relative to the current graph patch file. The argument is the patch name without the `.dsp` extension. Alternatively we can check if the `obj_type` exists as a local `faust.dsp` object and append this as a new `faustgen2~` object to the graph.

We can determine the amount of required i/o-lets from the highest numbered connection i/o-let. This will be the number that is forwarded to the next stage, even though a DSP patch could have more i/o than this. If they are not being patched they will not be constructed by the compiler.

Unit tests confirm the correct parsing and HeavyLang graph output from an input patch file.

In the `hv2ir` stage we create a new `HIrFaust` object that confirms the i/o-let configuration. Unit tests confirm the behavior and conversion of HeavyLang graph to a valid HeavyIR graph with expected connection objects and connection types. A full chain of patch, to HeavyLang, to HeavyIR test confirms the complete conversion.

## MVP Definition

A user can write a patch with `faustgen2~` and generate a HeavyLang and HeavyIR graph that contain the object with all its connections, with clear errors for wrong arguments, a missing patch file and mismatched connection types. C generation reports the object as not yet implemented.

## Future Improvements

After this comes the actual implementation during the `ir2c` stage. Here we will leverage faustdoctor together with the appropriate jinja2 templates to convert the faust patch into a proper Heavy object implementation.
