import shutil
import subprocess
from pathlib import Path

import pytest

from hvcc.core.hv2ir.HeavyIrException import HeavyIrException
from hvcc.core.hv2ir.HeavyLangObject import HeavyLangObject

STATIC = Path(__file__).parents[2] / "hvcc" / "generators" / "ir2c" / "static"

NAMES = ["a", "ab", "abc", "speed", "intensity", "feedback", "__hv_dpf_bpm",
         "sómething", "é", "café", "cafés", ""]
IDS = [n.encode("unicode_escape").decode() or "empty" for n in NAMES]

UBSAN = ["-fsanitize=undefined", "-fno-sanitize-recover=all"]

# hashes each argument at offsets 0 to 3 into an 8-byte aligned buffer
HASH_MAIN_C = """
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
"""

# a misaligned 32-bit load, which is exactly what the hash used to do
UBSAN_PROBE_C = """
int main(int argc, char **argv) {
  char buf[8] = {1, 2, 3, 4, 5, 6, 7, 8};
  unsigned *p = (unsigned *) (buf + 1);
  unsigned v = *p;
  return (v == 0xdeadbeef) + (argc > 99);
}
"""


def _compiler():
    return shutil.which("clang") or shutil.which("gcc") or shutil.which("cc")


def _build(cc, tmp_path, name, extra=()):
    src = tmp_path / f"{name}.c"
    src.write_text(HASH_MAIN_C)
    exe = tmp_path / name
    cmd = [cc, "-std=c11", "-O2", "-fsigned-char", "-DHV_SIMD_NONE",
           "-I", str(STATIC), str(src), str(STATIC / "HvUtils.c"), "-o", str(exe), *extra]
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    if proc.returncode != 0:
        pytest.fail(f"compiling {name} failed:\n{proc.stderr}")
    return exe


def _run(exe, args):
    return subprocess.run([str(exe), *args], check=False, capture_output=True, text=True)


def _run_ok(cmd):
    try:
        return subprocess.run(cmd, check=False, capture_output=True, text=True).returncode == 0
    except OSError:
        return False


@pytest.fixture(scope="session")
def hash_tool(tmp_path_factory):
    """hv_string_to_hash() built plainly: always available."""
    cc = _compiler()
    if cc is None:
        pytest.skip("no C compiler")
    return _build(cc, tmp_path_factory.mktemp("hvhash"), "hash")


@pytest.fixture(scope="session")
def ubsan_tool(tmp_path_factory):
    """hv_string_to_hash() built with UBSan, or None when UBSan can't check alignment.

    Proves the sanitizer works rather than just that the compiler accepted the flag: the
    probe must build *and* report the misaligned load, or the check would pass silently.
    """
    cc = _compiler()
    if cc is None:
        pytest.skip("no C compiler")
    tmp = tmp_path_factory.mktemp("hvhash_ubsan")
    probe_src = tmp / "probe.c"
    probe_src.write_text(UBSAN_PROBE_C)
    probe = tmp / "probe"
    if not _run_ok([cc, "-O2", *UBSAN, str(probe_src), "-o", str(probe)]):
        return None
    if _run(probe, []).returncode == 0:
        return None  # built, but did not catch the misaligned load
    return _build(cc, tmp, "hash_ubsan", UBSAN)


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


@pytest.mark.parametrize("name", NAMES, ids=IDS)
def test_c_hash_unaligned(hash_tool, name):
    """hashes match get_hash() at offsets 0-3, including names ending in non-ASCII bytes"""
    proc = _run(hash_tool, [name])
    assert proc.returncode == 0, proc.stderr
    got = proc.stdout.split()
    want = [f"{HeavyLangObject.get_hash(name):08x}"] * 4
    assert got == want


@pytest.mark.parametrize("name", NAMES, ids=IDS)
def test_c_hash_without_undefined_behaviour(ubsan_tool, name):
    """the same hashes under UBSan, which is the only thing that catches the unaligned load
    on hosts that perform it without error"""
    if ubsan_tool is None:
        pytest.skip("no working UBSan runtime: the unaligned read cannot be checked here")
    proc = _run(ubsan_tool, [name])
    assert proc.returncode == 0, proc.stderr
    got = proc.stdout.split()
    want = [f"{HeavyLangObject.get_hash(name):08x}"] * 4
    assert got == want
