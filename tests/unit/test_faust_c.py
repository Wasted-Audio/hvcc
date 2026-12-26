# Heavy Compiler Collection
# Copyright (C) 2026 Wasted Audio
#
# SPDX-License-Identifier: GPL-3.0-only

import types
from pathlib import Path
from subprocess import CalledProcessError

import pytest

import hvcc.generators.ir2c.SignalFaust as signal_faust
from hvcc.generators.HeavyGenException import HeavyGenException
from hvcc.generators.ir2c.SignalFaust import SignalFaust
from hvcc.types.IR import IRBuffer, IRSignalList


def test_C_struct():
    struct = SignalFaust.get_C_struct("faustgen", {"faust_id": 123})
    assert struct == "SignalFaust_123"


def test_C_free():
    free = SignalFaust.get_C_free("faustgen", "abc", {"faust_id": 123})
    assert free[0] == "sFaust_123_free(&sFaust_abc);"


def test_C_init():
    init = SignalFaust.get_C_init("faustgen", "abc", {"faust_id": 123})
    assert init[0] == "sFaust_123_init(&sFaust_abc, sampleRate);"


def test_C_onMessage():
    onMessage = SignalFaust.get_C_onMessage("faustgen", "abc", 0, {"faust_id": 123})
    assert onMessage[0] == "sFaust_123_onMessage(_c, &Context(_c)->sFaust_abc, 0, m);"

    onMessage = SignalFaust.get_C_onMessage("faustgen", "abc", 3, {"faust_id": 123})
    assert onMessage[0] == "sFaust_123_onMessage(_c, &Context(_c)->sFaust_abc, 3, m);"


def test_C_process():
    siglist = IRSignalList(
        id="abc",
        inputBuffers=[],
        outputBuffers=[]
    )

    process = SignalFaust.get_C_process(siglist, "faustgen", "abc", {"faust_id": 123})
    assert process[0] == "__hv_faust_123_f(&sFaust_abc);"

    siglist.inputBuffers = [IRBuffer(type="input", index=0), IRBuffer(type="input", index=1)]
    siglist.outputBuffers = [IRBuffer(type="output", index=0), IRBuffer(type="output", index=1)]

    process = SignalFaust.get_C_process(siglist, "faustgen", "abc", {"faust_id": 123})
    assert process[0] == "__hv_faust_123_f(&sFaust_abc, VIf(I0), VIf(I1), VOf(O0), VOf(O1));"


def test_C_gen_header():
    args = {
        "faust_id": 123,
        "num_inlets": 3,
        "num_outlets": 3,
        "version": 2
    }
    header, code = SignalFaust.get_C_gen_header_code("faustgen", "abc", args)
    assert header == "HvFaust_123.h"

    with open(Path(__file__).parent / "data/faust_gen_header.h", "r") as f:
        assert code == f.read()

    args = {
        "faust_id": 123,
        "num_inlets": 1,
        "num_outlets": 1,
        "version": 2
    }
    header, code = SignalFaust.get_C_gen_header_code("faustgen", "abc", args)
    assert header == "HvFaust_123.h"
    with open(Path(__file__).parent / "data/faust_gen_header_nosig.h", "r") as f:
        assert code == f.read()


def test_C_gen_impl():
    args = {
        "faust_id": 123,
        "num_inlets": 3,
        "num_outlets": 3,
        "version": 2
    }
    impl, code = SignalFaust.get_C_gen_impl_code("faustgen", "abc", args)
    assert impl == "HvFaust_123.c"

    with open(Path(__file__).parent / "data/faust_gen_impl.c", "r") as f:
        assert code == f.read()

    args = {
        "faust_id": 123,
        "num_inlets": 1,
        "num_outlets": 1,
        "version": 2
    }
    impl, code = SignalFaust.get_C_gen_impl_code("faustgen", "abc", args)
    assert impl == "HvFaust_123.c"

    with open(Path(__file__).parent / "data/faust_gen_impl_nosig.c", "r") as f:
        assert code == f.read()


def test_gen_faust(monkeypatch, tmp_path):
    calls = []

    def fake_call_faust(dsp_file, faust_args, lang):
        calls.append((dsp_file, faust_args, lang))
        return types.SimpleNamespace(source="/* generated */")

    monkeypatch.setattr(signal_faust, "call_faust", fake_call_faust)

    header_name, source = signal_faust.gen_faust(
        {"faust_id": 123, "faust_patch": str(tmp_path / "gain")}
    )

    assert header_name == "faust_123.h"
    assert source == "/* generated */"
    assert len(calls) == 1
    dsp_file, faust_args, lang = calls[0]
    assert dsp_file == str(tmp_path / "gain") + ".dsp"
    assert faust_args == [
        "-a", str(Path(signal_faust.__file__).parent / "templates/faust_dsp.h"),
        "-cn", "fst_123_dsp",
        "-single",
    ]
    assert lang == "c"


def test_gen_faust_fail(monkeypatch, tmp_path):
    def fake_call_faust(dsp_file, faust_args, lang):
        raise CalledProcessError(1, ["faust"])

    monkeypatch.setattr(signal_faust, "call_faust", fake_call_faust)

    with pytest.raises(HeavyGenException) as excinfo:
        signal_faust.gen_faust({"faust_id": 123, "faust_patch": str(tmp_path / "gain")})
        assert excinfo.value.message == "Cannot execute faust"
