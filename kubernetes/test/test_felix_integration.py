"""Integration checks for Felix upgrade-PR CI monitoring on this Python repo.

These tests exercise runtime dependencies Felix may upgrade. If an upgrade
breaks imports or basic APIs, CI fails and Dash can spawn remediate_pr_checks.
"""

from __future__ import annotations

import requests
import six
import urllib3
import yaml


def test_requests_runtime_api() -> None:
    """Pinned requests must stay compatible with Session usage Felix upgrades touch."""
    session = requests.Session()
    assert session.headers is not None
    prepared = requests.Request("GET", "https://example.com").prepare()
    assert prepared.method == "GET"
    assert prepared.url == "https://example.com/"


def test_urllib3_runtime_api() -> None:
    """urllib3 (requests transitive / direct pin) must remain importable."""
    assert urllib3.__version__
    pool = urllib3.PoolManager()
    assert pool is not None


def test_pyyaml_runtime_api() -> None:
    """PyYAML is a core kubernetes client dependency — keep safe_load working."""
    data = yaml.safe_load("apiVersion: v1\nkind: Pod\n")
    assert data["apiVersion"] == "v1"
    assert data["kind"] == "Pod"


def test_six_runtime_api() -> None:
    """six must remain available for kubernetes client compatibility shims."""
    assert six.PY3 is True
    assert six.text_type is str


def test_dependency_versions_are_reported() -> None:
    """Helpful failure output when remediation inspects CI logs."""
    versions = {
        "requests": getattr(requests, "__version__", "unknown"),
        "urllib3": getattr(urllib3, "__version__", "unknown"),
        "six": getattr(six, "__version__", "unknown"),
        "yaml": getattr(yaml, "__version__", "unknown"),
    }
    for name, version in versions.items():
        assert version, f"{name} version missing"
    print(versions)
