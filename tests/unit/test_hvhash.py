import shutil
import subprocess
from pathlib import Path

import pytest

from hvcc.core.hv2ir.HeavyIrException import HeavyIrException
from hvcc.core.hv2ir.HeavyLangObject import HeavyLangObject


def test_dpf_bpm_hash():
    name = "__hv_dpf_bpm"

    hash = HeavyLangObject.get_hash(name)
    assert hash == 0xDF8C2721


def test_diacritics_in_hash():
    name = "sómething"
    try:
        HeavyLangObject.get_hash(name)
    except HeavyIrException:
        assert False


def test_c_hash_unaligned(tmp_path):
    """hv_string_to_hash() matches get_hash() for strings at any alignment and with non-ASCII last bytes,
    and, where the compiler has UBSan, without undefined behaviour"""
    cc = shutil.which("clang") or shutil.which("cc")
    if cc is None:
        pytest.skip("no C compiler")
    static = Path(__file__).parents[2] / "hvcc" / "generators" / "ir2c" / "static"
    names = ["a", "ab", "abc", "speed", "intensity", "feedback", "__hv_dpf_bpm", "sómething", "é", "café", "cafés"]
    main = tmp_path / "main.c"
    main.write_text("""
#include <stdio.h>
#include <string.h>
#include "HvUtils.h"
int main(int argc, char **argv) {
  static char buf[64] __attribute__((aligned(8)));
  for (int i = 1; i < argc; ++i) {
    for (int offset = 0; offset < 4; ++offset) {
      strcpy(buf + offset, argv[i]);
      printf("%08x\\n", hv_string_to_hash(buf + offset));
    }
  }
  return 0;
}
""")
    exe = tmp_path / "hash"
    cmd = [cc, "-std=c11", "-O2", "-fsigned-char", "-DHV_SIMD_NONE",
           "-I", str(static), str(main), str(static / "HvUtils.c"), "-o", str(exe)]
    # UBSan catches the unaligned read, which x86 and arm64 hosts otherwise perform without error. Where it is not
    # available (MSVC, a GCC without libubsan), the test still compares the hashes, which catches the tail bytes.
    ubsan = ["-fsanitize=undefined", "-fno-sanitize-recover=all"]
    if subprocess.run(cmd + ubsan, check=False, capture_output=True).returncode != 0:
        subprocess.check_call(cmd)
    out = subprocess.check_output([str(exe), *names], text=True).split()
    expected = [f"{HeavyLangObject.get_hash(name):08x}" for name in names for _ in range(4)]
    assert out == expected
