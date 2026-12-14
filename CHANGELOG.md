CHANGELOG
=====

Next Release
-----

Features:

* Allow `faustgen2~` object in `pd2hv` and `hv2ir` compiler stages. Will give an error in `ir2c`

Bugfixes:

* OWL: build patches whose parameters have no default value (`[r Channel-A]`): no `HV_DEFAULT_CHANNEL_*` and no initial `setParameterValue()` for them
* `@raw` / `@owl`: a parameter without a default starts at the middle of its range, not at half its width (`@raw A 100 200` gave 50)
* `@hv_param` send and receive objects without a default start at the middle of their range
* `@hv_param` with a non-numeric value, or missing maximum, or reversed range now reports an error
* Fix bang handling on left inlet for binary operations
* `hv_string_to_hash()` reads the string with `memcpy()`: it read 4 bytes at a time through a `hv_uint32_t*`, which is undefined for strings that are not 4-byte aligned, and crashes where the compiler combines the reads into a multiple-word load (clang on Cortex-M)
* `hv_string_to_hash()` reads the last 1 to 3 bytes as unsigned: where `char` is signed, a name ending in non-ASCII bytes (`café`) hashed differently at runtime than at compile time, so it did not match `[route café]` or `[r café]`

0.18.0
-----

Features:

* New MetaModule generator
* Allow full type names in `[trigger]` object
* Generators: add `in_path` to signature
* Daisy: improve `display_process` discovery and fallback
* pd2gui: transparent knobs

Bugfixes:

* Drop empty expressions (#441)
* Correctly initialize default $arg2 of `delread~` to `0`
* c2js: Fix for newer emsdk requiring `-sDEFAULT_TO_CXX=1`
* NEON: correct sign of `__hv_fms_f` on ARMv8 (`[*~ k]` -> `[-~ k]` chains)
* SIMD: signal comparisons (`<~`, `>~`, `==~`, ...) output `1.0` instead of a bit mask
* pd2gui: improve float size and add width parameter
* pd2gui: correctly parse the order of objects and subpatches (breaking! - [ADR-008](docs/adr/ADR-008-Unified-GUI-Object-Order.md))
* AVX: no aligned 32-byte accesses to buffers that are only 16-byte aligned (`threshold~`, `exp`/`pow`, `lorenz~`)
* AVX: `phasor~` no longer halves the phase at every wrap

Tests:

* Add jinja2 filter coverage

Updates:

* Python typing syntax
* Custom Exceptions

0.17.3
-----

Features:

* pd2gui: support external send params on GUI objects
* Daisy: add new devkits to json2daisy, integration tests and docs
* DPF: support NanoVG `[nbx]` `log_mode` and `log_height`
* DPF: update NanoVG `[knob]` `setLabelStyle()`
* DPF: support port groups for parameters (#300)

Bugfixes:

* pd2gui: use correct value for `[nbx]` `log_height`
* Daisy: Seed1.1 codec initialization test (#422)
* Daisy: add delay_ticks option to CD4021 config (#404)
* DPF: use correct default port groups

Updates:

* Deprecate python 3.9
* Support python 3.15
* DPF: match port group indices with PD i/o (start at 1)
* DPF: improve parameter order: receive/event/send/out_event

0.17.2
-----

Features:

* Support `[inlet~]` object's control inlet and outlet
* DPF: support Event type using a button for ImGui
* DPF: support NanoVG slider integer quantization
* Daisy: align Switch3 behavior and docs with libDaisy implementation

Bugs:

* pd2gui: properly return on subpatch restore without GoP
* DPF: Better override for theme colors
* DPF: NanoVG gui_objects - missing label for toggle

Docs:

* Daisy: add included boards I/O
* DPF: document GUI generation
* General improvements

0.17.1
-----

Bugfixes:

* Correctly parse `cyclone/` prefix as optional for PdBinopObject

0.17.0
-----

Features:

* Support `list` object. Does not support tosymbol/fromsymbol
* Support `[route float]` for routing floats
* Support `trunc()` in `expr/expr~`
* Support `threshold~` object
* Allow `else/popmenu` (converted to `[f ]`)
* DPF: Allow theme overrides in NanoVG UI
* External Generator: Add current directory to search path

Bugfixes:

* Packing values to midi-out objects now works (#206)
* Packing values to makenote object fixed
* Resolve `msg_hasFormat` and `hv_msg_copy` inconsistencies (#61, #64)

Tests:

* Adding basic midi-out tests
* Move to using `ruff`
* Add tests and build for `arm`

0.16.2
-----

Features:

* multi-line `expr`/`expr~`

Bugfixes:

* Daisy: fix None in template

Refactor:

* Add pydantic type to pd2hv exports

0.16.1
-----

Bugfixes:

* Allow diacritics in send/receive (#344)
* Resolve absolute nam path (#377)
* Fix issue with Path in jinja2 environment
* Daisy: Don't show warning if board doesn't have display section (#349)

0.16.0
-----

Features:

* Add theme configuration to pd2gui model
* Add `flash_time` to pd2gui Bang parser
* Only parse GUI with `--gui` flag
* Port objects from cyclone
* Port `pdnam~` external using `MicroNAM`
* DPF: support `@hv_event` parameters
* DPF: Generate optional NanoVG UI code from `pd2gui` parser

Bugfixes:

* Skip empty values when restoring tables (#348)
* Only append to table when first value is a float
* Fix parsing multi-array objects (#373)
* GUI send/receive config for objects in subpatches
* DPF: also send BPM value to `__hv_dpf_bpm` when transport is not playing
* Wwise: use latest Windows SDK available locally instead of hardcoded version

Refactor:

* Migrate to Pathlib (note: Generator signature has changed!)
* GUI IR: stable IDs for graphs/canvas/comments; updated float/number fields; use specific GUI IR filename

Docs:

* Versioning

0.15.0
-----

Features:

* Unity Generator: change build system to use CMake - thanks to @michaelhartung
* Allow externing graphical arrays using `@hv_table`
* DPF: support and documentation for Audio Unit format (macOS)
* Daisy: support display parameters using `@hv_param`
* New pd2gui parser that creates an Intermediate Representation JSON with exposed UI objects
* Support for `expr` and most of its functions - thanks to @dgbillotte
* Support for `expr~` and most of its functions - thanks to @dgbillotte
* Add `HV_BARE_METAL` compiler macro for suppressing `HvUtils.h` warning

Cleanup:

* Daisy: allow more generic `HAS_MIDI` in the board.json

Docs:

* Add: Code Of Conduct
* Add: Contributing Guide

0.14.0
-----

Features:

* Metadata: optional Dict for external generators
* JS: audio inputs now work - thanks to @ZXMushroom63
* Generator: new FMOD generator - thanks to @michaelhartung
* Objects: support symbol in `[pack]` (not on first inlet!)
* Objects: support receive/send configuration for GUI objects

Bugfixes:

* Core: dereferencing type-punned pointer warning - thanks to @grrr
* Core: signed/unsigned mismatch in HvSignalTabwrite.h - thanks to @grrr
* c2dpf: portGroup template fix with i/o port 0 as CV
* c2wwise: use correct SDK header paths and allow any platform in the xml - thanks to @eu-ch

Updates:

* drop py3.8 - add py3.13
* integrate json2daisy library, tests and documentation
* move to libDaisy 8.x pin definitions

0.13.4
-----

Bugfixes:

* sending `[stop(` to `[line~]` when it's not running no longer jumps the current value (#188)
* JS: emsdk 4.0.7 EXPORTED_RUNTIME_METHODS
* Typing: move obj_perf to defaultdict()
* Documentation: corrections
* CI: move to ubuntu-22.04
* Dependency updates

0.13.3
-----

Bugfixes:

* Daisy: add ScopedIrqBlocker to several functions. Should fix midi input issues and potentially others.
* Daisy: use FIFO to buffer midi TX messages and call them in the main loop instead of during process()
* JS: Ignore windows batch if inside of MingW environment

0.13.2
-----

Bugfixes:

* Incorrect use of new extern formatting in ir2c and c2js templates

0.13.1
-----

Bugfixes:

* Intermediate Result performance counter
* OWL: MIDI Aftertouch fixes; Context name fix

Refactor:

* split `__init__.py` in to separate main and compiler sections
* CI: install tox requirements via poetry

0.13.0
-----

Features:

* Migrating to poetry for project management
* Standalone binary (only Linux for now)
* DPF: Allow modgui on desktop
* DPF: Enable host transport events without midi input
* JS: midi out and device select by @Reinissance
* Docs: general updates/corrections and improvements
* Allow loading external generator python module @eu-ch
* Meta: additional global setting to automatically set `HV_SIMD_NONE`
* Add version info to cli and IR result.

Bugfixes:

* Daisy template newline

Typing:

* HeavyLang and HeavyIR objects
* Compiler results
* Extern info
* Heavy IR Graph

0.12.1
-----

Features:

* Only disable DSP with new `--nodsp` flag
* Use pydantic types to define metadata objects
* DPF: CV flag in portgroups
* DPF: flag to disable scoped denormals

Bugfixes:

* wwise: allow Bang messages in OnSendMessageCallback()
* Improve `[cos~]` precision.

0.12.0
-----

* Core: parse remote/send messages
* Core: MIDI i/o added to memoryPool
* Core: support `[else/knob]` as `[float]`
* Daisy: set heavy context after hw.init()
* OWL: add Polytouchin and Polytouchout
* JS: webmidi input
* Docs: add instructions for loading custom samples in JS
* Small Bugfixes:
  * MIDI out objects in output Paremeters
  * JS: AudioWorklet fillTableWithFloatBuffer

0.11.0
-----

* Core: add attributes and send type to send params
* DPF: add "read only" outputParameter type based on send params
* JS: add output Parameter and output Event to generator and html template
* Daisy: update `wstd2daisy` and allow for setting `displayprocess` code into the template
* Testing: move `tinywav` to git submodule
* JS Bugfix: printHook and sendHook for AudioWorklet; mention emsdk limitations in docs
* Object Bugfix: `[stripnote]` missing right inlet
* Small Bugfixes:
  * set default name argument
  * `emcc` call on Windows - thanks to @vulcu
  * deallocation in test_signal - thanks to @eu-ch
  * quotes around WWISE paths - thanks to @eu-ch

0.10.0
-----

* Objects: `[bang~]`
* Object improvements: support `[clear(` message for `[delwrite~]`
* Documentation fixes/additions
* Daisy: ability to set samplerate and blocksize
* Daisy: adding midirealtimein, polytouchin/out, midiin (midiout WIP)
* Daisy: use `libdaisy_path` in meta config; both string/path and int/depth possible
* DPF: enum for UI parameter IDs
* DPF bugfixes: correct input PortGroup names; correct UI slider updates; midiout reimplementation
* Wwise: complete rewrite/refactor - now uses SDK build tools - thanks to @eu-ch !!
* Bugfix: correct alignment in AVX pow~ implementation
* Cleanup: remove deprecated build.json
* Deprecate py37, enable py312

0.9.0
-----

* Daisy: set bootloader type in Makefile
* Daisy: MIDI i/o for NoteOn/Off, ControlChange, ProgramChange, ChannelPressure, and PitchBend
* Daisy: USB MIDI toggle (disabled by debug printing)
* Daisy: allow for debug printing (off by default, increases program size due to formatting)
* DPF bugfixes: broken midi template include; MIDI_RT_CLOCK fails under certain conditions
* Pdext bugfixes: Windows library linking

0.8.0
-----

* DPF: enumerated parameters
* DPF: special `__hv_dpf_bpm` receiver of transport BPM value
* Pdext: migrate to `pd-lib-builder` and newer `m_pd.h` and add some initial documentation.
* deprecated: Fabric generator - no longer supported
* docs: updates on missing objects and limitations
* bugfix: issues #24, #50, #100, #106

0.7.0
-----

* improvements: add type annotations to all methods; run mypy over the whole library
* DPF: basic UI generation using dpf-widgets (imgui + modgui)
* DPF: basic port groups support
* abstractions: use duplicate of delread4~.pd for vd~.pd
* deprecated: internal Bela implementation (use downstream instead)
* docs: add notes
* docs: fix markdown syntax
* bugfixes: issues #86, #87 and #93

0.6.3
-----

* add polytouchin and polytouchout
* add tests for midi input objects
* bugfixes for midi objects bendin, ctlin, notein, pgmin, pgmout, touchin

0.6.2
-----

* dpf: add CLAP to docs; cleanup templates
* dpf: bugfix -> wrong frame count used for sendMessageToReceiverV()
* general: style fixes
* general: py311 support
* general: un/supported objects

0.6.1
-----

* bugfix: missing parameter in named arguments
* update: json2daisy

0.6.0
-----

* aligned memory and freed patch instance
* js: WASM AudioWorklet
* js: deprecate asm.js
* dpf: configurable subpath
* midi: add stripnote
* deprecate max2hv
* documentation updates
* code cleanup
* tests: refactor and deprecate test_uploader

0.5.0
-----

* c2owl generator
* migrate @owl to @raw
* c2daisy json2daisy integration
* enable control and signal tests
* push f-string usage

0.4.0
-----

* Midi realtime messages
* Host transport to midi-rt
* Midi message scheduling improvements
* Bugfix: minimum midi channel
* Bugfix: windows console_script

0.3.0
-----

* Midi I/O extensions for DPF
* Midi bugfixes for [notein], [pgmin], [touchin], [bendin], [midiin]
* Midi bugfixes for [noteout], [pgmout], [touchout], [bendout], [midiout]
* Midi docs update
* DPF minimal Midi examples

0.2.0
-----

* metadata json for generator config
* add trig attribute type
* Daisy platform support
* DPF cleanup + meta + trig
* documentation update
* DPF makefiles + meaningful values + docs

0.1.2
-----

* bump versions for pypi

0.1.0
-----

* python3 package
* pep8 checks
* update docs
* bundle utils into executable package
* add bool attribute type
* improve pd search paths

0.0.1
-----

* python3 fixes
* replace VST2 with DPF builds

0.0.0
-----

* code dump by enzienaudio
