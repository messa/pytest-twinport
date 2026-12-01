"""Pytest fixtures, registered through the `pytest11` entry point."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import ExitStack

from pytest import fixture

from ._lease import lease_port


@fixture
def twinport() -> Iterator[int]:
    """A free TCP/UDP port, reserved until the end of the test."""
    with lease_port() as port:
        yield port


@fixture
def twinport_factory() -> Iterator[Callable[[], int]]:
    """A callable returning a new free port, all reserved until the end of the test."""
    with ExitStack() as stack:
        yield _port_factory(stack)


@fixture(scope="session")
def twinport_session_factory() -> Iterator[Callable[[], int]]:
    """A callable returning a new free port, all reserved until the end of the session.

    Meant for session-scoped fixtures. Ports leased from a test stay reserved
    until the session ends, so use `twinport_factory` there.
    """
    with ExitStack() as stack:
        yield _port_factory(stack)


def _port_factory(stack: ExitStack) -> Callable[[], int]:
    def lease_twinport() -> int:
        """Lease a new free port, reserved until the fixture is torn down."""
        # The stack keeps a reference to the lease, so it is not garbage collected.
        return stack.enter_context(lease_port())

    return lease_twinport
