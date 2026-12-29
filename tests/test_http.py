#
# <meta:header>
#   <meta:licence>
#     Copyright (c) 2026, University of Manchester (http://www.manchester.ac.uk/)
#
#     This information is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.
#
#     This information is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.
#
#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <http://www.gnu.org/licenses/>.
#   </meta:licence>
# </meta:header>
#
# AIMetrics: [
#     {
#     "timestamp": "2026-12-29T12:47:00",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-flash",
#     "contribution": {
#       "value": 100,
#       "units": "%"
#       }
#     }
#   ]
#
"""HTTP-level tests against a local fake admin API."""

from __future__ import annotations

import asyncio
import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from fastmcp import Client

from calycopis_admin_tools.config import ServerConfig
from calycopis_admin_tools.server import create_server
from calycopis_admin_tools.tools import AdminTools
from conftest import (
    COMPUTE_ALLOCATION_UUID,
    COMPUTE_POOL_UUID,
    make_compute_allocation,
    make_compute_pool,
)


class FakeAdminServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self) -> None:
        self.requests: list[tuple[str, str, str | None]] = []
        self.pool_payload = json.loads(make_compute_pool().to_json())
        self.allocation_payload = json.loads(make_compute_allocation().to_json())
        super().__init__(("127.0.0.1", 0), FakeAdminHandler)


class FakeAdminHandler(BaseHTTPRequestHandler):
    server_version = "FakeAdmin/1.0"

    def log_message(self, format: str, *args: object) -> None:
        return

    def _record(self) -> None:
        self.server.requests.append(
            (
                self.command,
                self.path,
                self.headers.get("Authorization"),
            )
        )

    def _read_body(self) -> None:
        length = self.headers.get("Content-Length")
        if length:
            self.rfile.read(int(length))

    def _json(self, status: int, payload: object) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        self._record()
        if self.path == "/admin/pools/compute":
            self._json(200, [self.server.pool_payload])
            return
        if self.path == f"/admin/allocations/compute/{COMPUTE_ALLOCATION_UUID}":
            self._json(200, self.server.allocation_payload)
            return
        self._json(404, {"title": "Not Found", "status": 404})

    def do_POST(self) -> None:
        self._record()
        self._read_body()
        if self.path == f"/admin/pools/compute/{COMPUTE_POOL_UUID}/allocations":
            self.send_response(303)
            self.send_header(
                "Location",
                f"/admin/allocations/compute/{COMPUTE_ALLOCATION_UUID}",
            )
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self._json(404, {"title": "Not Found", "status": 404})


@pytest.fixture
def fake_broker():
    server = FakeAdminServer()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def _basic_header(username: str, password: str) -> str:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    return f"Basic {token}"


def test_admin_read_uses_basic_auth(fake_broker: FakeAdminServer) -> None:
    config = ServerConfig(
        broker_url=f"http://127.0.0.1:{fake_broker.server_port}",
        username="admin",
        password="secret",
    )
    tools = AdminTools(config)
    result = tools.list_compute_pools()
    assert result[0]["uuid"] == str(COMPUTE_POOL_UUID)
    assert fake_broker.requests == [
        (
            "GET",
            "/admin/pools/compute",
            _basic_header("admin", "secret"),
        )
    ]


def test_admin_read_uses_bearer_token(fake_broker: FakeAdminServer) -> None:
    config = ServerConfig(
        broker_url=f"http://127.0.0.1:{fake_broker.server_port}",
        bearer_token="bearer-value",
    )
    tools = AdminTools(config)
    tools.list_compute_pools()
    assert fake_broker.requests[0][2] == "Bearer bearer-value"


def test_allocation_create_follows_303(fake_broker: FakeAdminServer) -> None:
    config = ServerConfig(
        broker_url=f"http://127.0.0.1:{fake_broker.server_port}",
        username="admin",
        password="secret",
    )
    tools = AdminTools(config)
    result = tools.create_compute_allocation(
        COMPUTE_POOL_UUID,
        {"cores": 1, "memory": 2},
    )
    assert result["uuid"] == str(COMPUTE_ALLOCATION_UUID)
    assert [(method, path) for method, path, _ in fake_broker.requests] == [
        ("POST", f"/admin/pools/compute/{COMPUTE_POOL_UUID}/allocations"),
        ("GET", f"/admin/allocations/compute/{COMPUTE_ALLOCATION_UUID}"),
    ]
    assert all(
        authorization == _basic_header("admin", "secret")
        for _, _, authorization in fake_broker.requests
    )


def test_protocol_read_tool_uses_fake_http_broker(
    fake_broker: FakeAdminServer,
) -> None:
    config = ServerConfig(
        broker_url=f"http://127.0.0.1:{fake_broker.server_port}",
        username="admin",
        password="secret",
    )
    server = create_server(config)

    async def call() -> object:
        async with Client(server) as client:
            return await client.call_tool("admin_list_compute_pools", {})

    result = asyncio.run(call())
    assert result.data[0]["uuid"] == str(COMPUTE_POOL_UUID)
