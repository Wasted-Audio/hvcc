# Heavy Compiler Collection
# Copyright (C) 2025 Wasted Audio
#
# SPDX-License-Identifier: GPL-3.0-only

from pathlib import Path

import pytest

from hvcc.interpreters.pd2hv.PdParser import PdParser
from hvcc.interpreters.pd2hv.PdReceiveObject import PdReceiveObject
from hvcc.interpreters.pd2hv.PdSendObject import PdSendObject
from hvcc.interpreters.pd2hv.PdTriggerObject import PdTriggerObject


def test_single_array_in_subpatch(tmp_path: Path):
    pd_path = tmp_path / "single_array_subpatch.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#N canvas 0 0 450 250 (subpatch) 0;
#X array array1 4 float 2;
#A color 0;
#A width 2;
#X coords 0 1 100 -1 200 140 1;
#X restore 308 106 graph;
"""
    )

    graph = PdParser().graph_from_file(pd_path)

    assert not graph.get_notices().has_error

    subpatch = graph.get_objects()[0]
    tables = [obj for obj in subpatch.get_objects() if obj.obj_type == "table"]

    assert [table.obj_dict["name"] for table in tables] == ["array1"]


def test_multiple_arrays_in_subpatch(tmp_path: Path):
    pd_path = tmp_path / "multi_array_subpatch.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#N canvas 0 0 450 250 (subpatch) 0;
#X array array1 100 float 2;
#A color 0;
#A width 2;
#X array array2 100 float 0;
#A color 0;
#A width 1;
#X coords 0 1 100 -1 200 140 1;
#X restore 308 106 graph;
"""
    )

    graph = PdParser().graph_from_file(pd_path)

    assert not graph.get_notices().has_error

    subpatch = graph.get_objects()[0]
    tables = [obj for obj in subpatch.get_objects() if obj.obj_type == "table"]

    assert [table.obj_dict["name"] for table in tables] == ["array1", "array2"]


def test_multi_line_arrays(tmp_path: Path):
    pd_path = tmp_path / "multiline_arrays_subpatch.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#N canvas 0 0 450 250 (subpatch) 0;
#X array array1 4 float 2;
#A 0 0 1;
#A 2 2 3;
#A color 0;
#A width 2;
#X array array2 4 float 0;
#A 0 4 5;
#A 2 6 7;
#A color 0;
#A width 1;
#X coords 0 1 100 -1 200 140 1;
#X restore 308 106 graph;
"""
    )

    graph = PdParser().graph_from_file(pd_path)

    assert not graph.get_notices().has_error

    subpatch = graph.get_objects()[0]
    tables = [obj for obj in subpatch.get_objects() if obj.obj_type == "table"]

    assert [table.obj_dict["name"] for table in tables] == ["array1", "array2"]
    assert [table.obj_dict["values"] for table in tables] == [
        [0.0, 1.0, 2.0, 3.0],
        [4.0, 5.0, 6.0, 7.0],
    ]


def test_nam_path(tmp_path: Path):
    pd_path = tmp_path / "nam_path.pd"
    pd_path.write_text(
        """#N canvas 827 239 734 565 12;
#X obj 86 129 pdnam~ test.nam;
""")

    graph = PdParser().graph_from_file(pd_path)
    notices = graph.get_notices()
    assert not notices.has_error
    assert not notices.errors

    nam_object = graph.get_objects()[0].get_objects()[1]
    assert Path(nam_object.obj_dict["nam"]) == tmp_path / "test.nam"


def test_trigger_convert_args():
    convert_args = PdTriggerObject._PdTriggerObject__convert_args  # pyright: ignore

    assert convert_args(["any"]) == ["a"]
    assert convert_args(["float"]) == ["f"]
    assert convert_args(["symbol"]) == ["s"]
    assert convert_args(["bang"]) == ["b"]
    assert convert_args(["unknown"]) == ["unknown"]


@pytest.mark.parametrize("cls, obj_type, prefix", [
    (PdReceiveObject, "r", ""),
    (PdReceiveObject, "r~", "sndrcv_sig_"),
    (PdReceiveObject, "catch~", "thrwctch_sig_"),
    (PdSendObject, "s", ""),
    (PdSendObject, "s~", "sndrcv_sig_"),
    (PdSendObject, "throw~", "thrwctch_sig_"),
])
def test_extern_name(cls, obj_type: str, prefix: str):
    unnamed = cls(obj_type, [])
    assert unnamed.to_hv().args["name"] == prefix

    named = cls(obj_type, ["test"])
    assert named.to_hv().args["name"] == f"{prefix}test"


@pytest.mark.parametrize("cls, cls_name", [(PdReceiveObject, "receive"), (PdSendObject, "send")])
def test_hv_param(cls: type[PdReceiveObject] | type[PdSendObject], cls_name: str):
    # Correct usage
    param = cls(cls_name, ["test", "@hv_param"])
    notices = param.get_notices()
    assert not notices.has_error
    assert param.attributes["min"] == 0
    assert param.attributes["max"] == 1
    assert param.attributes["default"] == 0.5

    range = cls(cls_name, ["test", "@hv_param", "0", "2", "1"])
    notices = range.get_notices()
    assert not notices.has_error
    assert range.attributes["min"] == 0
    assert range.attributes["max"] == 2
    assert range.attributes["default"] == 1

    range_default = cls(cls_name, ["test", "@hv_param", "0", "2"])
    notices = range_default.get_notices()
    assert not notices.has_error
    assert range_default.attributes["min"] == 0
    assert range_default.attributes["max"] == 2
    assert range_default.attributes["default"] == 1

    event = cls(cls_name, ["test", "@hv_event"])
    assert isinstance(event.to_hv().args, dict)
    assert event.to_hv().args["extern"] == "event"
    notices = event.get_notices()
    assert not notices.has_error
    assert event.attributes == {}

    typed = cls(cls_name, ["test", "@hv_param", "0", "2", "1", "int"])
    notices = typed.get_notices()
    assert not notices.has_error
    assert typed.attributes["type"] == "int"

    # Errors
    only_min = cls(cls_name, ["test", "@hv_param", "10"])
    notices = only_min.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "needs a minimum and a maximum value" in notices.errors[0].message
    assert "Parameter test needs" in notices.errors[0].message

    receiver = cls(cls_name, ["test", "@hv_param", "2", "0"])
    notices = receiver.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "Minimum parameter value is greater than the maximum" in notices.errors[0].message

    default_out_of_range = cls(cls_name, ["test", "@hv_param", "0", "2", "3"])
    notices = default_out_of_range.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "Default parameter value is not within the valid range" in notices.errors[0].message

    bad_value = cls(cls_name, ["test", "@hv_param", "0", "not_a_number"])
    notices = bad_value.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "must be numbers" in notices.errors[0].message
