"""Day 1 installation smoke test.

This checks packaging only. It does not claim that any audit rule exists.
"""

import causaltslint


def test_package_imports_with_development_version() -> None:
    """The installed package exposes an explicit development version."""
    assert causaltslint.__version__ == "0.1.0.dev0"

