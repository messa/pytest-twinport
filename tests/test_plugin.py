from socket import socket


def test_twinport_fixture_holds_the_port_during_the_test(pytester):
    pytester.makepyfile(
        """
        from socket import socket

        from pytest import raises


        def test_port(twinport):
            assert twinport % 2 == 1
            with socket() as guard, raises(OSError):
                guard.bind(("127.0.0.1", twinport - 1))
            with socket() as server:
                server.bind(("127.0.0.1", twinport))
        """
    )
    pytester.runpytest().assert_outcomes(passed=1)


def test_twinport_fixture_releases_the_port_after_the_test(pytester):
    pytester.makepyfile(
        """
        from socket import socket

        guards = []


        def test_first(twinport):
            guards.append(twinport - 1)


        def test_second():
            with socket() as sock:
                sock.bind(("127.0.0.1", guards[0]))
        """
    )
    pytester.runpytest("-p", "no:randomly").assert_outcomes(passed=2)


def test_factory_returns_different_ports_and_releases_them(pytester):
    pytester.makepyfile(
        """
        from socket import socket

        from pytest import raises

        ports = []


        def test_factory(twinport_factory):
            ports.extend(twinport_factory() for _ in range(20))
            assert len(set(ports)) == 20
            for port in ports:
                with socket() as sock, raises(OSError):
                    sock.bind(("127.0.0.1", port - 1))


        def test_released():
            for port in ports:
                with socket() as sock:
                    sock.bind(("127.0.0.1", port - 1))
        """
    )
    pytester.runpytest("-p", "no:randomly").assert_outcomes(passed=2)


def test_lease_port_supports_custom_fixture_scopes(pytester):
    pytester.makepyfile(
        """
        from pytest import fixture

        from pytest_twinport import lease_port


        @fixture(scope="session")
        def server_port():
            with lease_port() as port:
                yield port


        def test_one(server_port):
            assert server_port


        def test_two(server_port):
            assert server_port
        """
    )
    pytester.runpytest().assert_outcomes(passed=2)


def test_session_factory_holds_ports_until_the_end_of_the_session(pytester):
    pytester.makepyfile(
        """
        from socket import socket

        from pytest import fixture, raises


        ports = []


        @fixture(scope="session")
        def cluster(twinport_session_factory):
            return [twinport_session_factory() for _ in range(3)]


        def test_first(cluster):
            ports.extend(cluster)
            assert len(set(ports)) == 3


        def test_second():
            for port in ports:
                with socket() as sock, raises(OSError):
                    sock.bind(("127.0.0.1", port - 1))


        def test_zz_write_ports(pytestconfig):
            pytestconfig.rootpath.joinpath("ports.txt").write_text(" ".join(map(str, ports)))
        """
    )
    pytester.runpytest("-p", "no:randomly").assert_outcomes(passed=3)
    for port in map(int, pytester.path.joinpath("ports.txt").read_text().split()):
        with socket() as sock:
            sock.bind(("127.0.0.1", port - 1))


def test_factories_are_named_functions(pytester):
    pytester.makepyfile(
        """
        def test_names(twinport_factory, twinport_session_factory):
            assert twinport_factory.__name__ == "lease_twinport"
            assert twinport_session_factory.__name__ == "lease_twinport"
            assert twinport_factory.__doc__
        """
    )
    pytester.runpytest().assert_outcomes(passed=1)
