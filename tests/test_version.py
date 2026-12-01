from importlib.metadata import version

import pytest_twinport


def test_version_matches_the_package_metadata():
    assert pytest_twinport.__version__ == version("pytest-twinport")
