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
#     "timestamp": "2026-12-29T12:50:00",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-flash",
#     "contribution": {
#       "value": 100,
#       "units": "%"
#       }
#     },
#     {
#     "timestamp": "2026-12-29T12:44:00",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-flash",
#     "contribution": {
#       "value": 2,
#       "units": "%"
#       }
#     }
#   ]
#
"""Opt-in integration check against a running Calycopis admin API."""

from __future__ import annotations

import os
from uuid import UUID, uuid4

import pytest

from calycopis_admin_tools.config import ConfigError, ServerConfig
from calycopis_admin_tools.tools import AdminTools

pytestmark = pytest.mark.integration

START = "2030-01-01T00:00:00Z"
END = "2030-01-02T00:00:00Z"


def _live_tools() -> AdminTools:
    if os.environ.get("CALYCOPIS_ADMIN_INTEGRATION") != "1":
        pytest.skip("set CALYCOPIS_ADMIN_INTEGRATION=1 to run the live admin test")
    try:
        config = ServerConfig.from_env()
    except ConfigError as error:
        pytest.skip(f"live admin configuration is unavailable: {error}")
    if not config.allow_writes:
        pytest.skip("set CALYCOPIS_ADMIN_ALLOW_WRITES=true for the live admin test")
    return AdminTools(config)


def test_compute_allocation_and_policy_cycle() -> None:
    tools = _live_tools()
    pools = tools.list_compute_pools()
    assert pools, "the broker returned no compute pools"
    pool_uuid = UUID(pools[0]["uuid"])
    unique = uuid4().hex

    allocation_uuid = None
    policy_uuid = None
    try:
        allocation = tools.create_compute_allocation(
            pool_uuid,
            {
                "cores": 1,
                "memory": 1,
                "start": START,
                "end": END,
            },
        )
        allocation_uuid = UUID(allocation["uuid"])
        policy = tools.create_compute_policy(
            pool_uuid,
            {
                "kind": "memory-floor",
                "name": f"integration-floor-{unique}",
                "minimumMemory": 1,
            },
        )
        policy_uuid = UUID(policy["uuid"])

        updated_allocation = tools.update_compute_allocation(
            allocation_uuid,
            {
                "kind": "uri:compute-allocation-update",
                "cores": 2,
                "memory": 2,
                "start": START,
                "end": END,
            },
        )
        assert updated_allocation["cores"] == 2
        assert tools.get_compute_allocation(allocation_uuid)["memory"] == 2

        updated_policy = tools.update_compute_policy(
            policy_uuid,
            {
                "kind": "uri:compute-memory-floor-policy-update",
                "name": f"integration-floor-{unique}-updated",
                "minimumMemory": 1,
            },
        )
        assert updated_policy["name"].endswith("-updated")
        assert tools.get_compute_policy(policy_uuid)["minimumMemory"] == 1
    finally:
        if policy_uuid is not None:
            tools.delete_compute_policy(policy_uuid)
        if allocation_uuid is not None:
            tools.delete_compute_allocation(allocation_uuid)
