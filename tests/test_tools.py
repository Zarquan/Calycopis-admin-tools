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
"""Tests for the admin tool implementations."""

from __future__ import annotations

import pytest

from calycopis_adminapi_client.models import (
    AdminComputeAllocationCreate,
    AdminComputeMemoryFloorPolicyCreate,
    AdminComputePoolCreate,
    AdminIdentityCreate,
    AdminStorageAllocationCreate,
    AdminStoragePolicyCreate,
    AdminStoragePoolCreate,
    AdminUpdate,
)
from calycopis_admin_tools.tools import AdminTools
from conftest import (
    COMPUTE_ALLOCATION_UUID,
    COMPUTE_POLICY_UUID,
    COMPUTE_POOL_UUID,
    STORAGE_ALLOCATION_UUID,
    STORAGE_POLICY_UUID,
    STORAGE_POOL_UUID,
)

IDENTITY_BODY = {"username": "new-user", "password": "new-secret"}
COMPUTE_POOL_BODY = {"name": "new-pool", "description": "test pool"}
COMPUTE_POOL_UPDATE = {
    "kind": "uri:compute-pool-update",
    "priority": 5,
    "enabled": False,
}
COMPUTE_ALLOCATION_BODY = {"cores": 2, "memory": 4}
COMPUTE_ALLOCATION_UPDATE = {
    "kind": "uri:compute-allocation-update",
    "cores": 3,
    "memory": 6,
}
COMPUTE_POLICY_BODY = {
    "kind": "memory-floor",
    "name": "floor",
    "minimumMemory": 128,
}
COMPUTE_POLICY_UPDATE = {
    "kind": "uri:compute-memory-floor-policy-update",
    "name": "floor",
    "minimumMemory": 256,
}
STORAGE_POOL_BODY = {"name": "new-storage", "storageClass": "VOLUME"}
STORAGE_POOL_UPDATE = {
    "kind": "uri:storage-pool-update",
    "priority": 5,
    "enabled": False,
}
STORAGE_ALLOCATION_BODY = {"size": 20}
STORAGE_ALLOCATION_UPDATE = {
    "kind": "uri:storage-allocation-update",
    "size": 30,
}
STORAGE_POLICY_BODY = {
    "kind": "size-floor",
    "name": "size-floor",
    "minimumSize": 10,
}
STORAGE_POLICY_UPDATE = {
    "kind": "uri:storage-size-floor-policy-update",
    "name": "size-floor",
    "minimumSize": 20,
}


def test_compute_read_tools(tools: AdminTools, fake_client) -> None:
    pools = tools.list_compute_pools()
    assert pools[0]["uuid"] == str(COMPUTE_POOL_UUID)
    assert tools.get_compute_pool(COMPUTE_POOL_UUID)["name"] == "default"
    allocations = tools.list_compute_allocations(COMPUTE_POOL_UUID)
    assert allocations[0]["uuid"] == str(COMPUTE_ALLOCATION_UUID)
    assert (
        tools.get_compute_allocation(COMPUTE_ALLOCATION_UUID)["cores"] == 1
    )
    policies = tools.list_compute_policies(COMPUTE_POOL_UUID)
    assert policies[0]["uuid"] == str(COMPUTE_POLICY_UUID)
    assert tools.get_compute_policy(COMPUTE_POLICY_UUID)["minimumMemory"] == 128
    assert fake_client.compute_pools.list_calls == 1
    assert fake_client.compute_pools.select_calls == [COMPUTE_POOL_UUID]
    assert fake_client.compute_allocations.list_calls == [COMPUTE_POOL_UUID]
    assert fake_client.compute_allocations.select_calls == [COMPUTE_ALLOCATION_UUID]
    assert fake_client.compute_policies.list_calls == [COMPUTE_POOL_UUID]
    assert fake_client.compute_policies.select_calls == [COMPUTE_POLICY_UUID]


def test_storage_read_tools(tools: AdminTools, fake_client) -> None:
    pools = tools.list_storage_pools()
    assert pools[0]["uuid"] == str(STORAGE_POOL_UUID)
    assert tools.get_storage_pool(STORAGE_POOL_UUID)["storageClass"] == "VOLUME"
    allocations = tools.list_storage_allocations(STORAGE_POOL_UUID)
    assert allocations[0]["uuid"] == str(STORAGE_ALLOCATION_UUID)
    assert tools.get_storage_allocation(STORAGE_ALLOCATION_UUID)["size"] == 10
    policies = tools.list_storage_policies(STORAGE_POOL_UUID)
    assert policies[0]["uuid"] == str(STORAGE_POLICY_UUID)
    assert tools.get_storage_policy(STORAGE_POLICY_UUID)["minimumSize"] == 10
    assert fake_client.storage_pools.list_calls == 1
    assert fake_client.storage_pools.select_calls == [STORAGE_POOL_UUID]
    assert fake_client.storage_allocations.list_calls == [STORAGE_POOL_UUID]
    assert fake_client.storage_allocations.select_calls == [STORAGE_ALLOCATION_UUID]
    assert fake_client.storage_policies.list_calls == [STORAGE_POOL_UUID]
    assert fake_client.storage_policies.select_calls == [STORAGE_POLICY_UUID]


def test_create_identity_hides_password(tools: AdminTools, fake_client) -> None:
    result = tools.create_identity(IDENTITY_BODY)
    assert result == {
        "uuid": "11111111-1111-4111-8111-111111111111",
        "username": "new-user",
    }
    identity = fake_client.admin_identity.create_calls[0]
    assert isinstance(identity, AdminIdentityCreate)
    assert identity.username == "new-user"
    assert "password" not in result


def test_compute_write_tools(tools: AdminTools, fake_client) -> None:
    assert tools.create_compute_pool(COMPUTE_POOL_BODY)["name"] == "default"
    assert tools.update_compute_pool(COMPUTE_POOL_UUID, COMPUTE_POOL_UPDATE)[
        "uuid"
    ] == str(COMPUTE_POOL_UUID)
    assert tools.create_compute_allocation(
        COMPUTE_POOL_UUID,
        COMPUTE_ALLOCATION_BODY,
    )["uuid"] == str(COMPUTE_ALLOCATION_UUID)
    assert tools.update_compute_allocation(
        COMPUTE_ALLOCATION_UUID,
        COMPUTE_ALLOCATION_UPDATE,
    )["uuid"] == str(COMPUTE_ALLOCATION_UUID)
    deleted = tools.delete_compute_allocation(COMPUTE_ALLOCATION_UUID)
    assert deleted == {
        "deleted": True,
        "resource": "compute-allocation",
        "uuid": str(COMPUTE_ALLOCATION_UUID),
    }
    assert tools.create_compute_policy(
        COMPUTE_POOL_UUID,
        COMPUTE_POLICY_BODY,
    )["uuid"] == str(COMPUTE_POLICY_UUID)
    assert tools.update_compute_policy(
        COMPUTE_POLICY_UUID,
        COMPUTE_POLICY_UPDATE,
    )["uuid"] == str(COMPUTE_POLICY_UUID)
    assert tools.delete_compute_policy(COMPUTE_POLICY_UUID) == {
        "deleted": True,
        "resource": "compute-policy",
        "uuid": str(COMPUTE_POLICY_UUID),
    }

    assert fake_client.compute_pools.create_calls[0].name == "new-pool"
    pool_update = fake_client.compute_pools.update_calls[0][1]
    assert isinstance(pool_update, AdminUpdate)
    assert pool_update.kind == "uri:compute-pool-update"
    allocation = fake_client.create_compute_allocation_calls[0][1]
    assert isinstance(allocation, AdminComputeAllocationCreate)
    assert allocation.cores == 2
    allocation_update = fake_client.compute_allocations.update_calls[0][1]
    assert isinstance(allocation_update, AdminUpdate)
    assert fake_client.compute_allocations.delete_calls == [
        COMPUTE_ALLOCATION_UUID
    ]
    policy = fake_client.compute_policies.create_calls[0][1]
    assert isinstance(policy, AdminComputeMemoryFloorPolicyCreate)
    assert policy.minimum_memory == 128
    policy_update = fake_client.compute_policies.update_calls[0][1]
    assert isinstance(policy_update, AdminUpdate)
    assert fake_client.compute_policies.delete_calls == [COMPUTE_POLICY_UUID]
    assert fake_client.create_compute_allocation_calls[0][0] == COMPUTE_POOL_UUID


def test_storage_write_tools(tools: AdminTools, fake_client) -> None:
    assert tools.create_storage_pool(STORAGE_POOL_BODY)["name"] == "volume"
    assert tools.update_storage_pool(STORAGE_POOL_UUID, STORAGE_POOL_UPDATE)[
        "uuid"
    ] == str(STORAGE_POOL_UUID)
    assert tools.create_storage_allocation(
        STORAGE_POOL_UUID,
        STORAGE_ALLOCATION_BODY,
    )["uuid"] == str(STORAGE_ALLOCATION_UUID)
    assert tools.update_storage_allocation(
        STORAGE_ALLOCATION_UUID,
        STORAGE_ALLOCATION_UPDATE,
    )["uuid"] == str(STORAGE_ALLOCATION_UUID)
    assert tools.delete_storage_allocation(STORAGE_ALLOCATION_UUID) == {
        "deleted": True,
        "resource": "storage-allocation",
        "uuid": str(STORAGE_ALLOCATION_UUID),
    }
    assert tools.create_storage_policy(
        STORAGE_POOL_UUID,
        STORAGE_POLICY_BODY,
    )["uuid"] == str(STORAGE_POLICY_UUID)
    assert tools.update_storage_policy(
        STORAGE_POLICY_UUID,
        STORAGE_POLICY_UPDATE,
    )["uuid"] == str(STORAGE_POLICY_UUID)
    assert tools.delete_storage_policy(STORAGE_POLICY_UUID) == {
        "deleted": True,
        "resource": "storage-policy",
        "uuid": str(STORAGE_POLICY_UUID),
    }

    storage_pool = fake_client.storage_pools.create_calls[0]
    assert isinstance(storage_pool, AdminStoragePoolCreate)
    assert storage_pool.storage_class == "VOLUME"
    pool_update = fake_client.storage_pools.update_calls[0][1]
    assert isinstance(pool_update, AdminUpdate)
    allocation = fake_client.create_storage_allocation_calls[0][1]
    assert isinstance(allocation, AdminStorageAllocationCreate)
    allocation_update = fake_client.storage_allocations.update_calls[0][1]
    assert isinstance(allocation_update, AdminUpdate)
    assert fake_client.storage_allocations.delete_calls == [
        STORAGE_ALLOCATION_UUID
    ]
    policy = fake_client.storage_policies.create_calls[0][1]
    assert isinstance(policy, AdminStoragePolicyCreate)
    assert policy.minimum_size == 10
    policy_update = fake_client.storage_policies.update_calls[0][1]
    assert isinstance(policy_update, AdminUpdate)
    assert fake_client.storage_policies.delete_calls == [STORAGE_POLICY_UUID]
    assert fake_client.create_storage_allocation_calls[0][0] == STORAGE_POOL_UUID


def test_compute_pool_create_dispatches_concrete_model(tools: AdminTools, fake_client) -> None:
    tools.create_compute_pool(COMPUTE_POOL_BODY)
    assert isinstance(fake_client.compute_pools.create_calls[0], AdminComputePoolCreate)


def test_identity_create_dispatches_concrete_model(tools: AdminTools, fake_client) -> None:
    tools.create_identity(IDENTITY_BODY)
    assert isinstance(fake_client.admin_identity.create_calls[0], AdminIdentityCreate)


def test_invalid_update_raises_value_error(tools: AdminTools) -> None:
    with pytest.raises(ValueError):
        tools.update_compute_pool(
            COMPUTE_POOL_UUID,
            {"kind": "not-a-known-update"},
        )


def test_wrong_policy_kind_raises_value_error(tools: AdminTools) -> None:
    with pytest.raises(ValueError):
        tools.create_compute_policy(
            COMPUTE_POOL_UUID,
            {"kind": "size-floor", "name": "wrong-family"},
        )
