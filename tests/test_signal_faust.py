# Copyright (C) 2014-2018 Enzien Audio, Ltd.
# Copyright (C) 2022-2026 Wasted Audio
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

import argparse
import os
import shutil
from pathlib import Path

import pytest
from faustdoctor.call_faust import FaustVersion, FaustVersionError, ensure_faust_version

from tests.framework.base_signal import TestPdSignalBase


class TestPdSignalFaustPatches(TestPdSignalBase):
    SCRIPT_DIR = Path(__file__).parent
    TEST_DIR = Path(Path(__file__).parent, "pd", "signal_faust")

    try:
        ensure_faust_version(FaustVersion(2, 70, 0))
    except (FaustVersionError, ValueError, OSError) as e:
        if os.environ.get("CI"):
            pytest.fail(str(e))
        pytest.skip("Faust is not installed or has incorrect version", allow_module_level=True)

    def test_osc(self):
        self._test_signal_patch("test-osc.pd")

    def test_stereo(self):
        self._test_signal_patch("test-stereo.pd")

    def test_stereo_unconnected(self):
        self._test_signal_patch("test-stereo-unconnected.pd")

    def test_dual(self):
        self._test_signal_patch("test-dual.pd")

    def test_double(self):
        self._test_signal_patch("test-double.pd")


def main():
    parser = argparse.ArgumentParser(
        description="A script used to generate golden files for signal tests.")
    parser.add_argument(
        "pd_path",
        help="A Pd patch to render to WAV.")
    parser.add_argument(
        "--simd",
        default="HV_SIMD_NONE",
        help="Possible values are 'HV_SIMD_NONE', 'HV_SIMD_SSE', 'HV_SIMD_SSE_FMA', 'HV_SIMD_AVX', or HV_SIMD_NEON.")
    parser.add_argument(
        "--samplerate", "-r",
        type=int,
        default=48000,
        help="Defaults to 48000.")
    parser.add_argument(
        "--blocksize", "-b",
        type=int,
        default=480,
        help="Defaults to 480.")
    parser.add_argument(
        "--numblocks", "-n",
        type=int,
        default=100,
        help="Defaults to 100.")
    parser.add_argument(
        "--verbose", "-v",
        help="Show debugging information.",
        action="count")
    args = parser.parse_args()

    tester = TestPdSignalFaustPatches()
    tester.setUp()

    out_dir = tester._run_hvcc(Path(args.pd_path))
    assert out_dir is not None
    c_src_dir = out_dir / "c"

    shutil.copy2(tester.SCRIPT_DIR / "src/test_signal.c", c_src_dir)
    for name in ("tinywav.h", "tinywav.c"):
        shutil.copy2(tester.SCRIPT_DIR / "src/tinywav" / name, c_src_dir)
    c_sources = list(c_src_dir.iterdir())

    wav_path = tester.compile_and_run(
        c_sources,
        out_dir,
        args.samplerate,
        args.blocksize,
        args.numblocks,
        flag=args.simd)

    if args.verbose:
        print(os.path.abspath(wav_path))


if __name__ == "__main__":
    main()
