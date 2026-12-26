# Heavy Compiler Collection
# Copyright (C) 2026 Wasted Audio
#
# SPDX-License-Identifier: GPL-3.0-only

from pathlib import Path

import pytest

from hvcc.core.hv2ir.HeavyLangObject import HeavyLangObject
from hvcc.interpreters.pd2hv.NotificationEnum import NotificationEnum
from hvcc.interpreters.pd2hv.PdGraph import PdGraph
from hvcc.interpreters.pd2hv.PdParser import PdParser


def test_faustgen_patch(tmp_path: Path):
    """ Test parsing of faustgen2~ objects with different patch argument formats.
    """

    faust_patch = tmp_path / "gain.dsp"
    faust_name = faust_patch.parent / faust_patch.stem
    faust_patch.write_text(
        """process = _;"""
    )
    # Absolute path of faust patch
    pd_path = tmp_path / "faust_patch.pd"
    pd_path.write_text(
        f"""#N canvas 827 239 734 565 12;
#X obj 86 129 faustgen2~ {faust_name};
""")

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert not notices.has_error
    assert not notices.errors

    hv_graph = graph.to_hv()
    _, obj = next(iter(hv_graph.objects.items()))
    assert obj.type == "__faustgen~"
    assert obj.args["faust_patch"] == str(faust_name)
    assert obj.args["faust_id"] == HeavyLangObject.get_hash(str(faust_name))

    # relative path of faust patch
    pd_path = tmp_path / "faust_patch.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#X obj 86 129 faustgen2~ gain;
""")

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert not notices.has_error
    assert not notices.errors

    hv_graph = graph.to_hv()
    _, obj = next(iter(hv_graph.objects.items()))
    assert obj.type == "__faustgen~"
    assert obj.args["faust_patch"] == str(faust_name)

    # faust patch as object name
    pd_path = tmp_path / "faust_patch_name.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#X obj 86 129 gain~;
""")

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert not notices.has_error
    assert not notices.errors

    hv_graph = graph.to_hv()
    _, obj = next(iter(hv_graph.objects.items()))
    assert obj.type == "__faustgen~"
    assert obj.args["faust_patch"] == str(faust_name)

    # faust patch as object name in sub-path
    faust_patch = tmp_path / "examples" / "gain.dsp"
    faust_patch.parent.mkdir(parents=True, exist_ok=True)
    faust_name = faust_patch.parent / faust_patch.stem
    faust_patch.write_text(
        """process = _;"""
    )
    pd_path = tmp_path / "faust_patch_name.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#X obj 86 129 examples/gain~;
""")

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert not notices.has_error
    assert not notices.errors

    hv_graph = graph.to_hv()
    _, obj = next(iter(hv_graph.objects.items()))
    assert obj.type == "__faustgen~"
    assert obj.args["faust_patch"] == str(faust_name)


def test_faustgen_args_errors(tmp_path: Path):
    no_arg_path = tmp_path / "faust_no_arg.pd"
    no_arg_path.write_text(
        """#N canvas 827 239 734 565 12;
#X obj 86 129 faustgen2~;
""")

    graph = PdParser().graph_from_file(no_arg_path)
    notices = graph.get_notices()
    assert len(notices.errors) == 1
    assert "No patch arguments" in notices.errors[0].message

    faust_patch = tmp_path / "gain.dsp"
    faust_name = faust_patch.parent / faust_patch.stem
    faust_patch.write_text(
        """process = _;"""
    )
    multi_arg_path = tmp_path / "faust_multi_arg.pd"
    multi_arg_path.write_text(
        f"""#N canvas 827 239 734 565 12;
#X obj 86 129 faustgen2~ {faust_name} extra;
""")

    graph = PdParser().graph_from_file(multi_arg_path)
    notices = graph.get_notices()
    assert len(notices.errors) == 1
    assert "Only a single patch argument is allowed" in notices.errors[0].message


@pytest.mark.requires_faust
def test_faustgen_iolets(tmp_path: Path):
    faust_patch = tmp_path / "stereogain.dsp"
    faust_name = faust_patch.parent / faust_patch.stem
    faust_patch.write_text(
        """process = _,_;"""
    )
    pd_path = tmp_path / "faust_iolets.pd"
    pd_path.write_text(
        f"""#N canvas 827 239 734 565 12;
#X obj 144 126 faustgen2~ {faust_name};
#X obj 144 67 loadbang;
#X obj 144 158 print;
#X obj 287 67 osc~ 220;
#X obj 287 158 dac~ 1 2;
#X msg 144 93 gain 1;
#X connect 0 0 2 0;
#X connect 0 1 4 0;
#X connect 0 2 4 1;
#X connect 1 0 5 0;
#X connect 3 0 0 1;
#X connect 3 0 0 2;
#X connect 5 0 0 0;
""")

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert not notices.has_error
    assert not notices.errors

    hv_graph = graph.to_hv()
    faustgen_id, faustgen_obj = next(
        (obj_id, obj) for obj_id, obj in hv_graph.objects.items() if obj.type == "__faustgen~"
    )

    inlet_types = {
        conn.conn_to.inlet: conn.type
        for conn in hv_graph.connections
        if conn.conn_to.id == faustgen_id
    }
    outlet_types = {
        conn.conn_from.outlet: conn.type
        for conn in hv_graph.connections
        if conn.conn_from.id == faustgen_id
    }

    assert faustgen_obj.args['num_inlets'] == 3
    assert faustgen_obj.args['num_outlets'] == 3
    assert inlet_types == {0: "-->", 1: "~f>", 2: "~f>"}
    assert outlet_types == {0: "-->", 1: "~f>", 2: "~f>"}


@pytest.mark.requires_faust
def test_faustgen_mixed_inlets(tmp_path: Path):
    faust_patch = tmp_path / "gain.dsp"
    faust_name = faust_patch.parent / faust_patch.stem
    faust_patch.write_text(
        """process = _;"""
    )
    pd_path = tmp_path / "faust_mixed_inlets.pd"
    pd_path.write_text(
        f"""#N canvas 827 239 734 565 12;
#N canvas 0 0 200 200 mixed0 0;
#X obj 10 10 outlet -~>;
#X restore 50 50 pd mixed0;
#N canvas 0 0 200 200 mixed1 0;
#X obj 10 10 outlet -~>;
#X restore 150 50 pd mixed1;
#X obj 100 120 faustgen2~ {faust_name};
#X connect 0 0 2 0;
#X connect 1 0 2 1;
""")

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert not notices.has_error
    assert not notices.errors

    hv_graph = graph.to_hv()
    faustgen_id, faustgen_obj = next(
        (obj_id, obj) for obj_id, obj in hv_graph.objects.items() if obj.type == "__faustgen~"
    )

    assert faustgen_obj.args['num_inlets'] == 2
    assert faustgen_obj.args['num_outlets'] == 2

    inlet_types = {
        conn.conn_to.inlet: conn.type
        for conn in hv_graph.connections
        if conn.conn_to.id == faustgen_id
    }
    assert inlet_types == {0: "-->", 1: "~f>"}


def test_faustgen_incorrect_connections(tmp_path: Path):
    faust_patch = tmp_path / "gain.dsp"
    faust_patch.write_text(
        """process = _;"""
    )
    pd_path = tmp_path / "faust_incorrect_connections.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#X obj 144 126 faustgen2~ gain;
#X obj 144 67 loadbang;
#X obj 144 158 print;
#X obj 287 67 osc~ 220;
#X obj 287 158 dac~ 1;
#X msg 144 93 gain 1;
#X connect 0 0 4 0;
#X connect 0 1 2 0;
#X connect 1 0 5 0;
#X connect 3 0 0 0;
#X connect 5 0 0 1;
""")


    graph: PdGraph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert notices.has_error
    assert notices.errors

    for err in notices.errors:
        assert err.enum == NotificationEnum.ERROR_UNSUPPORTED_CONNECTION


def test_faustgen_missing_dsp(tmp_path: Path):
    pd_path = tmp_path / "faust_missing_dsp.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#X obj 144 126 faustgen2~ missing;
"""
    )

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1

    assert notices.errors[0].enum == NotificationEnum.ERROR_GENERIC
    assert notices.errors[0].message.endswith(f"Faust patch not found: {tmp_path}/missing.dsp")

    hv_graph = graph.to_hv()
    _, obj = next(iter(hv_graph.objects.items()))
    assert obj.args["faust_id"] == 0
    assert obj.args["faust_patch"] == "missing"
    assert obj.args["num_inlets"] == 0
    assert obj.args["num_outlets"] == 0
