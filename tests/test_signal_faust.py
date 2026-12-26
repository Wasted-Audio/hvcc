# Heavy Compiler Collection
# Copyright (C) 2026 Wasted Audio
#
# SPDX-License-Identifier: GPL-3.0-only

import argparse
import os
import shutil
from pathlib import Path

import pytest

from tests.framework.base_signal import TestPdSignalBase

pytestmark = pytest.mark.requires_faust


class TestPdSignalFaustPatches(TestPdSignalBase):
    SCRIPT_DIR = Path(__file__).parent
    TEST_DIR = Path(Path(__file__).parent, "pd", "signal_faust")

    def test_osc1(self):
        self._test_signal_patch("test-osc1.pd")

    def test_stereo1(self):
        self._test_signal_patch("test-stereo1.pd")

    def test_stereo_unconnected1(self):
        self._test_signal_patch("test-stereo-unconnected1.pd")

    def test_dual1(self):
        self._test_signal_patch("test-dual1.pd")

    def test_double1(self):
        self._test_signal_patch("test-double1.pd")

    def test_osc2(self):
        self._test_signal_patch("test-osc2.pd")

    def test_stereo2(self):
        self._test_signal_patch("test-stereo2.pd")

    def test_stereo_unconnected2(self):
        self._test_signal_patch("test-stereo-unconnected2.pd")

    def test_dual2(self):
        self._test_signal_patch("test-dual2.pd")

    def test_double2(self):
        self._test_signal_patch("test-double2.pd")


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
