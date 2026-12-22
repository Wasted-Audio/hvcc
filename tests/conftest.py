import os
import shutil

import pytest
from faustdoctor.call_faust import FaustVersion, FaustVersionError, ensure_faust_version

FAUST_MIN_VERSION = FaustVersion(2, 70, 0)


def _faust_status() -> str:
    """ Return an empty string if a suitable faust is available, else the reason. """
    if shutil.which("faust") is None:
        return "faust is not installed"
    try:
        ensure_faust_version(FAUST_MIN_VERSION)
    except (FaustVersionError, ValueError, OSError) as e:
        return str(e)
    return ""


def pytest_collection_modifyitems(config, items):
    marked = [item for item in items if "requires_faust" in item.keywords]
    if not marked:
        return

    reason = _faust_status()
    if not reason:
        return

    if os.environ.get("CI"):
        raise pytest.UsageError(f"faust is required in CI: {reason}")

    skip = pytest.mark.skip(reason=f"faust is not installed or has incorrect version: {reason}")
    for item in marked:
        item.add_marker(skip)
