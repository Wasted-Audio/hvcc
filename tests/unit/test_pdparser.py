from pathlib import Path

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
    assert not graph.get_notices().has_error

    nam_object = graph.get_objects()[0].get_objects()[1]
    assert Path(nam_object.obj_dict["nam"]) == tmp_path / "test.nam"


def test_trigger_convert_args():
    convert_args = PdTriggerObject._PdTriggerObject__convert_args  # pyright: ignore

    assert convert_args(["any"]) == ["a"]
    assert convert_args(["float"]) == ["f"]
    assert convert_args(["symbol"]) == ["s"]
    assert convert_args(["bang"]) == ["b"]
    assert convert_args(["unknown"]) == ["unknown"]


def test_receive_param():
    receive_param = PdReceiveObject("receive", ["test", "@hv_param"])
    assert receive_param.attributes["min"] == 0
    assert receive_param.attributes["max"] == 1
    assert receive_param.attributes["default"] == 0.5
    notices = receive_param.get_notices()
    assert not notices.has_error

    receive_range = PdReceiveObject("receive", ["test", "@hv_param", "0", "2", "1"])
    assert receive_range.attributes["min"] == 0
    assert receive_range.attributes["max"] == 2
    assert receive_range.attributes["default"] == 1

    receive_range_default = PdReceiveObject("receive", ["test", "@hv_param", "0", "2"])
    assert receive_range_default.attributes["min"] == 0
    assert receive_range_default.attributes["max"] == 2
    assert receive_range_default.attributes["default"] == 1

    receive_only_min = PdReceiveObject("receive", ["test", "@hv_param", "10"])
    notices = receive_only_min.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "needs a minimum and a maximum value" in notices.errors[0].message

    receiver = PdReceiveObject("receive", ["test", "@hv_param", "2", "0"])
    notices = receiver.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "Minimum parameter value is greater than the maximum" in notices.errors[0].message

    receive_default_out_of_range = PdReceiveObject("receive", ["test", "@hv_param", "0", "2", "3"])
    notices = receive_default_out_of_range.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "Default parameter value is not within the valid range" in notices.errors[0].message

    receiver_bad_value = PdReceiveObject("receive", ["test", "@hv_param", "0", "not_a_number"])
    notices = receiver_bad_value.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "must be numbers" in notices.errors[0].message


def test_send_param():
    send_param = PdSendObject("send", ["test", "@hv_param"])
    assert send_param.attributes["min"] == 0
    assert send_param.attributes["max"] == 1
    assert send_param.attributes["default"] == 0.5
    notices = send_param.get_notices()
    assert not notices.has_error

    send_range = PdSendObject("send", ["test", "@hv_param", "0", "2", "1"])
    assert send_range.attributes["min"] == 0
    assert send_range.attributes["max"] == 2
    assert send_range.attributes["default"] == 1

    send_range_default = PdSendObject("send", ["test", "@hv_param", "0", "2"])
    assert send_range_default.attributes["min"] == 0
    assert send_range_default.attributes["max"] == 2
    assert send_range_default.attributes["default"] == 1

    send_only_min = PdSendObject("send", ["test", "@hv_param", "10"])
    notices = send_only_min.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "needs a minimum and a maximum value" in notices.errors[0].message

    send_invalid = PdSendObject("send", ["test", "@hv_param", "2", "0"])
    notices = send_invalid.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "Minimum parameter value is greater than the maximum" in notices.errors[0].message

    send_default_out_of_range = PdSendObject("send", ["test", "@hv_param", "0", "2", "3"])
    notices = send_default_out_of_range.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "Default parameter value is not within the valid range" in notices.errors[0].message

    send_bad_value = PdSendObject("send", ["test", "@hv_param", "0", "not_a_number"])
    notices = send_bad_value.get_notices()
    assert notices.has_error
    assert len(notices.errors) == 1
    assert "must be numbers" in notices.errors[0].message
