# ADR-009: Faust2Heavy Initial Support

Date: 2026-11-29

Issues:

- https://github.com/Wasted-Audio/hvcc/issues/482
- https://github.com/Wasted-Audio/hvcc/issues/483

## Context

We want to support `faustgen2~` object. For this we need to allow the usage of it in Pd patches and then create a Heavy Graph implementation. After this the graph needs to be converted to an Intermediate Representation that can be forwarded to the `ir2c` stage. At this point we only need a clean conversion of the patch. The final C implementation will be done later.

## Decision

We will extend `pd2hv` and `hv2ir` compiler stages to allow the use of `faustgen2~` objects. In `pd2hv` a new `PdFaustObject` is created that validates the object arguments and correctly constructs connection types and number of i/o-lets. The first i/o-let will always be for control messages. All other i/o-lets are for signals only.

When Faust DSP patch is supplied as the first (and only) argument we check that the file exists. Either as an absolute path or as one relative to the current graph patch file. The argument is the patch name without the `.dsp` extension.

We can determine the amount of required i/o-lets from the highest numbered connection i/o-let. This will be the number that is forwarded to the next stage, even though a DSP patch could have more i/o than this. If they are not being patched they will not be constructed by the compiler.

Unit tests confirm the correct parsing and HeavyLang graph output from an input patch file.

In the `hv2ir` stage we create a new `HIrFaust` object that confirms the i/o-let configuration. Unit tests confirm the behavior and conversion of HeavyLang graph to a valid HeavyIR graph with expected connection objects and connection types. A full chain of patch, to HeavyLang, to HeavyIR test confirms the complete conversion.

## MVP Definition

A user can use `faustgen2~` object without errors and be able to generate both a HeavyLang and HeavyIR graph that includes the object and all its connections.

## Future Improvements

After this comes the actual implementation during the `ir2c` stage. Here we will leverage faustdoctor together with the appropriate jinja2 templates to convert the faust patch into a proper Heavy object implementation.
