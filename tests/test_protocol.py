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
#     "timestamp": "2026-12-29T12:46:00",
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
"""FastMCP protocol-level tests."""

from __future__ import annotations

import asyncio
import json
from typing import Any, Callable

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from calycopis_admin_tools.config import ServerConfig
from calycopis_admin_tools.server import (
    READ_TOOL_NAMES,
    TOOL_NAMES,
    WRITE_TOOL_NAMES,
    create_server,
)
from conftest import COMPUTE_POOL_UUID


def _run(server: Any, callback: Callable[[Any], Any]) -> Any:
    async def wrapped() -> Any:
        async with Client(server) as client:
            return await callback(client)

    return asyncio.run(wrapped())


def test_read_only_server_lists_only_read_tools(config: ServerConfig, fake_client) -> None:
    server = create_server(config, lambda ignored: fake_client)
    tools = _run(server, lambda client: client.list_tools())
    assert {tool.name for tool in tools} == set(READ_TOOL_NAMES)
    assert not (set(WRITE_TOOL_NAMES) & {tool.name for tool in tools})
    assert all(tool.annotations.read_only_hint for tool in tools)


def test_write_server_lists_all_tools(write_config: ServerConfig, fake_client) -> None:
    server = create_server(write_config, lambda ignored: fake_client)
    tools = _run(server, lambda client: client.list_tools())
    assert {tool.name for tool in tools} == set(TOOL_NAMES)
    by_name = {tool.name: tool for tool in tools}
    assert by_name["admin_delete_compute_policy"].annotations.read_only_hint is False
    assert by_name["admin_delete_compute_policy"].annotations.destructive_hint is True
    assert by_name["admin_create_compute_pool"].annotations.read_only_hint is False
    assert by_name["admin_get_compute_pool"].annotations.read_only_hint is True


def test_protocol_calls_read_tool(config: ServerConfig, fake_client) -> None:
    server = create_server(config, lambda ignored: fake_client)

    async def call(client: Any) -> Any:
        return await client.call_tool(
            "admin_list_compute_pools",
            {},
        )

    result = _run(server, call)
    assert result.data[0]["uuid"] == "22222222-2222-4222-8222-222222222222"


def test_protocol_calls_write_tool(write_config: ServerConfig, fake_client) -> None:
    server = create_server(write_config, lambda ignored: fake_client)

    async def call(client: Any) -> Any:
        return await client.call_tool(
            "admin_create_compute_policy",
            {
                "pool_uuid": str(COMPUTE_POOL_UUID),
                "body": {
                    "kind": "memory-floor",
                    "name": "floor",
                    "minimumMemory": 128,
                },
            },
        )

    result = _run(server, call)
    assert result.data["kind"] == "memory-floor"


def test_protocol_validation_error_hides_password(
    write_config: ServerConfig,
    fake_client,
) -> None:
    server = create_server(write_config, lambda ignored: fake_client)

    async def call(client: Any) -> Any:
        return await client.call_tool(
            "admin_create_identity",
            {"body": {"password": "identity-secret"}},
        )

    with pytest.raises(ToolError) as captured:
        _run(server, call)
    payload = json.loads(str(captured.value))
    assert payload["error"]["kind"] == "validation-error"
    assert "identity-secret" not in json.dumps(payload)
