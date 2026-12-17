from pathlib import Path

from hvcc.compiler import compile_dataflow


def _compile_owl(tmp_path: Path, patch: str) -> Path:
    pd_path = tmp_path / "owl_channels.pd"
    pd_path.write_text(patch)
    out_path = tmp_path / "out_dir"
    meta_path = tmp_path / "meta.json"
    meta_path.write_text('{"name": "owl_channels"}')

    result = compile_dataflow(
        in_path=pd_path,
        out_dir=out_path,
        patch_meta_file=meta_path,
        generators=["owl"],
    )

    assert result.root['c2owl'].notifs.has_error is False, result.root['c2owl'].notifs
    return out_path / "Source"


def test_channel_parameters_without_default(tmp_path: Path):
    # [r Channel-A] / [s Channel-B] name OWL parameters without @owl attributes: they have no default value
    out = _compile_owl(tmp_path, """#N canvas 0 0 400 300 12;
#X obj 20 20 r Channel-A;
#X obj 20 60 sig~;
#X obj 20 100 dac~;
#X obj 120 20 loadbang;
#X msg 120 60 0.5;
#X obj 120 100 s Channel-B;
#X connect 0 0 1 0;
#X connect 1 0 2 0;
#X connect 1 0 2 1;
#X connect 3 0 4 0;
#X connect 4 0 5 0;
""")
    constants = (out / "HeavyOwlConstants.h").read_text()
    patch = (out / "HeavyOWL_owl_channels.hpp").read_text()
    assert "#define HV_MIN_CHANNEL_A 0" in constants
    assert "HV_DEFAULT_CHANNEL_A" not in constants
    assert "setParameterValue(PARAMETER_A, HV_DEFAULT_CHANNEL_A)" not in patch


def test_owl_parameter_with_default(tmp_path: Path):
    out = _compile_owl(tmp_path, """#N canvas 0 0 400 300 12;
#X obj 20 20 r gain @owl A 0 2 0.5;
#X obj 20 60 sig~;
#X obj 20 100 dac~;
#X connect 0 0 1 0;
#X connect 1 0 2 0;
#X connect 1 0 2 1;
""")
    constants = (out / "HeavyOwlConstants.h").read_text()
    patch = (out / "HeavyOWL_owl_channels.hpp").read_text()
    assert "#define HV_DEFAULT_CHANNEL_A 0.25" in constants
    assert "setParameterValue(PARAMETER_A, HV_DEFAULT_CHANNEL_A);" in patch
