# ADR-010: Faust2Heavy Signal Processing

Date: 2026-12-21

Issues:

- https://github.com/Wasted-Audio/hvcc/issues/484

## Context

This ADR expands on [ADR-009: Faust2Heavy Initial Support](ADR-009-Faust2Heavy-Initial-Support.md).

In order to support the `faustgen2~` object in the `ir2c` step we need to generate a new `HeavyObject` that integrates converted Faust DSP code. A user is able to add the same DSP multiple times in their patch, so we need to make sure that the code is only generated once.

## Decision

For each Faust DSP file we create a unique `faust_id` identifier based on a hash of the resolved file path. This way if a patch uses the same DSP multiple times we get the same identifier. This is added to the `pd2hv` step which we also adjust to call `faust` (using `faustdoctor`) in order to get the correct DSP input and output counts, replacing the connection based counting from [ADR-009](ADR-009-Faust2Heavy-Initial-Support.md). The results of this count are cached so that multiple calls using the same DSP file don't cause additional Faust builds. For consistency we rename the patch argument to `faust_patch` as well.

We extend the `ir2c` stage with a new `SignalFaust` class based on `HeavyObject`. This class returns all of the required structs, file sets, free, init, onMessage and process code based on `faust_id`. For `SignalNam` there was already a `get_C_gen_header_code` method added which is called by `ir2c` and we will use the same hook here. We add a new `get_C_gen_impl_code` method for the C implementation. These methods are based on `jinja2` templates that implement the base header and C code.

In order to retrieve the `faust_id` for the generated function names we adjust `get_C_struct` and `get_C_def` with an additional argument that passes the object args dictionary.

In `ir2c` we can then call the `get_C_gen_header_code` and `get_C_gen_impl_code` methods. We first check if the `faust_id` of our object has already been introduced, in which case we can skip the generation. Likewise the actual Faust code is created using a new `gen_faust` function if it was not already added by a previous object. For `gen_faust` we add a new Faust architecture file that defines `max()` and `min()` functions, because they are required by generated Faust C code. We also include `CInterface.h` from Faust as part of the static files, because our generated C code requires it. We don't modify this file so there is a license exception for users to include it in their projects.

We also rename the internal object name to `__faustgen~` for simplicity.

More unit and end-to-end tests are added to ensure consistency in the code generation and functionality. Expected DSP output is checked against known golden wav files. This adds `faust` (minimum version 2.70.0) as a dependency in the CI, but if it's not available (outside of CI) these signal tests will be skipped.

## MVP Definition

A user can write a patch using multiple `faustgen2~` objects and generate and compile the Faust DSP code into a working compiled Heavy patch. The user can include multiple such objects and using duplicate objects generates their required C headers and implementations once, while creating multiple instances in the graph.

## Future Improvements

After this we can integrate control message handling to connect parameters and return patch information.

We may also investigate supporting the older `faustgen~` object, which uses a different order of output connections.
