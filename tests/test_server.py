from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest.mock import ANY

import pytest

from tests.forge import Forge

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class RunningServer:
    url: str
    folder: Path
    process: subprocess.Popen[str]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))

        return int(sock.getsockname()[1])


def _get(url: str) -> Any:
    with urllib.request.urlopen(url, timeout=2) as response:
        return json.load(response)


def _post(url: str, body: Mapping[str, Any]) -> Any:
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )

    with urllib.request.urlopen(request, timeout=2) as response:
        return response.status, json.load(response)


def _wait_for(url: str, process: subprocess.Popen[str]) -> None:
    deadline = time.monotonic() + 20

    while time.monotonic() < deadline:
        assert process.poll() is None, "the server stopped before it answered"

        try:
            _get(url)
        except OSError:  # pragma: no cover
            time.sleep(0.1)
        else:
            return

    pytest.fail("the server did not answer in time")  # pragma: no cover


@pytest.fixture(scope="module")
def server(tmp_path_factory: pytest.TempPathFactory) -> Iterator[RunningServer]:
    # A subprocess in its own folder: the logging config of the server writes
    # `app.log` to the working directory and reconfigures logging for the process.
    folder = tmp_path_factory.mktemp("server")
    port = _free_port()
    process = subprocess.Popen(
        [sys.executable, "-m", "tests.appler.cli", str(port), "/api"],
        cwd=folder,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )

    try:
        url = f"http://127.0.0.1:{port}"
        _wait_for(f"{url}/openapi.json", process)

        yield RunningServer(url, folder, process)
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_should_serve_the_sample_app_under_the_given_path(
    server: RunningServer,
) -> None:
    document = _get(f"{server.url}/openapi.json")

    assert document["info"]["title"] == "Apple API"
    assert document["servers"] == [{"url": "/api"}]


def test_should_create_and_read_an_item_through_the_real_server(
    server: RunningServer,
    forge: Forge,
) -> None:
    apple = forge.apple().json()

    assert _get(f"{server.url}/apples")["data"] == {"apples": [], "count": 0}

    status, created = _post(f"{server.url}/apples", apple)
    assert (status, created["code"]) == (201, 201)

    assert _get(f"{server.url}/apples")["data"] == {
        "apples": [apple.with_a(id=ANY)],
        "count": 1,
    }


def test_should_write_the_log_file_the_config_asks_for(server: RunningServer) -> None:
    assert (server.folder / "app.log").exists()


def test_should_run_the_startup_handlers_before_serving(server: RunningServer) -> None:
    assert (server.folder / "before_run.txt").read_text() == "done"
