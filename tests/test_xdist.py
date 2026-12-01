from pytest import importorskip


WORKERS = 4


def test_xdist_workers_get_different_ports(pytester):
    # The job with the lowest dependencies runs without the dev group.
    importorskip("xdist")
    results = pytester.mkdir("results")
    pytester.makepyfile(
        f"""
        from pathlib import Path
        from socket import socket
        from time import monotonic, sleep

        from pytest import fixture


        RESULTS = Path({str(results)!r})


        @fixture(scope="session")
        def cluster(twinport_session_factory):
            return [twinport_session_factory() for _ in range(3)]


        def test_ports(worker_id, twinport, twinport_factory, cluster):
            ports = [twinport, twinport_factory(), *cluster]
            # Hold the ports as running servers would, until every worker has
            # its own, so that the leases overlap in time.
            servers = [socket() for _ in ports]
            for server, port in zip(servers, ports):
                server.bind(("127.0.0.1", port))
            RESULTS.joinpath(worker_id).write_text(" ".join(map(str, ports)))
            deadline = monotonic() + 30
            while len(list(RESULTS.iterdir())) < {WORKERS}:
                assert monotonic() < deadline, "the other workers did not start"
                sleep(0.01)
            for server in servers:
                server.close()
        """
    )
    # --dist each runs the test once on every worker, all at the same time.
    pytester.runpytest("-n", str(WORKERS), "--dist", "each").assert_outcomes(passed=WORKERS)
    ports = [int(port) for path in results.iterdir() for port in path.read_text().split()]
    assert len(ports) == 5 * WORKERS
    assert len(set(ports)) == len(ports)
