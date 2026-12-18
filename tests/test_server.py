from apexdevkit.server import LoggingConfig, Sentry, UvicornServer


def test_should_configure_the_server_fluently() -> None:
    server = UvicornServer({}).with_host("127.0.0.1").and_port("9000").on_path("/api")

    assert (server.host, server.port, server.path) == ("127.0.0.1", 9000, "/api")


def test_should_accept_an_integer_port() -> None:
    assert UvicornServer({}).and_port(8080).port == 8080


def test_should_run_startup_handlers_in_order() -> None:
    calls: list[str] = []
    server = (
        UvicornServer({})
        .before_run(lambda: calls.append("first"))
        .before_run(lambda: calls.append("second"))
    )

    server.on_startup()

    assert calls == ["first", "second"]


def test_should_do_nothing_on_startup_without_handlers() -> None:
    UvicornServer({}).on_startup()


def test_should_skip_sentry_without_a_dsn() -> None:
    Sentry(dsn="").setup()


def test_should_log_at_the_configured_level() -> None:
    config = LoggingConfig(level="20").as_dict()

    assert config["version"] == 1
    assert config["handlers"]["console"]["level"] == 20
    assert "console" in config["handlers"]
    assert "file" in config["handlers"]
