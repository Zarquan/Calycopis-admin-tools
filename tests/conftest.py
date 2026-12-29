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
#     "timestamp": "2026-12-29T12:45:00",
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
"""Shared fixtures for the admin-tools tests."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

import pytest

from calycopis_admin_tools.config import ServerConfig
from calycopis_admin_tools.tools import AdminTools
from calycopis_adminapi_client.models import (
    AdminComputeAllocation,
    AdminComputeMemoryFloorPolicy,
    AdminComputePool,
    AdminIdentity,
    AdminStorageAllocation,
    AdminStoragePool,
    AdminStorageSizeFloorPolicy,
)

IDENTITY_UUID = UUID("11111111-1111-4111-8111-111111111111")
COMPUTE_POOL_UUID = UUID("22222222-2222-4222-8222-222222222222")
COMPUTE_ALLOCATION_UUID = UUID("33333333-3333-4333-8333-333333333333")
COMPUTE_POLICY_UUID = UUID("44444444-4444-4444-8444-444444444444")
STORAGE_POOL_UUID = UUID("55555555-5555-4555-8555-555555555555")
STORAGE_ALLOCATION_UUID = UUID("66666666-6666-4666-8666-666666666666")
STORAGE_POLICY_UUID = UUID("77777777-7777-4777-8777-777777777777")
USERNAME = "admin"
PASSWORD = "admin-secret"
NOW = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)


def make_identity() -> AdminIdentity:
    return AdminIdentity(uuid=IDENTITY_UUID, username="new-user")


def make_compute_pool() -> AdminComputePool:
    return AdminComputePool(
        uuid=COMPUTE_POOL_UUID,
        name="default",
        description="test pool",
        priority=10,
        enabled=True,
        created=NOW,
    )


def make_compute_allocation() -> AdminComputeAllocation:
    return AdminComputeAllocation(
        uuid=COMPUTE_ALLOCATION_UUID,
        pool=COMPUTE_POOL_UUID,
        cores=1,
        memory=1,
        start=NOW,
        created=NOW,
    )


def make_compute_policy() -> AdminComputeMemoryFloorPolicy:
    return AdminComputeMemoryFloorPolicy(
        uuid=COMPUTE_POLICY_UUID,
        pool=COMPUTE_POOL_UUID,
        kind="memory-floor",
        name="floor",
        created=NOW,
        minimum_memory=128,
    )


def make_storage_pool() -> AdminStoragePool:
    return AdminStoragePool(
        uuid=STORAGE_POOL_UUID,
        name="volume",
        description="test storage pool",
        priority=10,
        enabled=True,
        storage_class="VOLUME",
        created=NOW,
    )


def make_storage_allocation() -> AdminStorageAllocation:
    return AdminStorageAllocation(
        uuid=STORAGE_ALLOCATION_UUID,
        pool=STORAGE_POOL_UUID,
        size=10,
        start=NOW,
        created=NOW,
    )


def make_storage_policy() -> AdminStorageSizeFloorPolicy:
    return AdminStorageSizeFloorPolicy(
        uuid=STORAGE_POLICY_UUID,
        pool=STORAGE_POOL_UUID,
        kind="size-floor",
        name="size-floor",
        created=NOW,
        minimum_size=10,
    )


class FakeAdminIdentityApi:
    def __init__(self, client: "FakeAdminClient") -> None:
        self.client = client
        self.create_calls: list[Any] = []

    def admin_identity_create(self, identity: Any) -> AdminIdentity:
        self.create_calls.append(identity)
        return self.client.identity


class FakeComputePoolsApi:
    def __init__(self, client: "FakeAdminClient") -> None:
        self.client = client
        self.list_calls: int = 0
        self.select_calls: list[UUID] = []
        self.create_calls: list[Any] = []
        self.update_calls: list[tuple[UUID, Any]] = []

    def compute_pool_list(self) -> list[AdminComputePool]:
        self.list_calls += 1
        return [self.client.compute_pool]

    def compute_pool_select(self, pool_uuid: UUID) -> AdminComputePool:
        self.select_calls.append(pool_uuid)
        return self.client.compute_pool

    def compute_pool_create(self, body: Any) -> AdminComputePool:
        self.create_calls.append(body)
        return self.client.compute_pool

    def compute_pool_update(self, pool_uuid: UUID, update: Any) -> AdminComputePool:
        self.update_calls.append((pool_uuid, update))
        return self.client.compute_pool


class FakeComputeAllocationsApi:
    def __init__(self, client: "FakeAdminClient") -> None:
        self.client = client
        self.list_calls: list[UUID] = []
        self.select_calls: list[UUID] = []
        self.update_calls: list[tuple[UUID, Any]] = []
        self.delete_calls: list[UUID] = []

    def compute_pool_allocation_list(
        self, pool_uuid: UUID
    ) -> list[AdminComputeAllocation]:
        self.list_calls.append(pool_uuid)
        return [self.client.compute_allocation]

    def compute_allocation_select(
        self, allocation_uuid: UUID
    ) -> AdminComputeAllocation:
        self.select_calls.append(allocation_uuid)
        return self.client.compute_allocation

    def compute_allocation_update(
        self,
        allocation_uuid: UUID,
        update: Any,
    ) -> AdminComputeAllocation:
        self.update_calls.append((allocation_uuid, update))
        return self.client.compute_allocation

    def compute_allocation_delete(self, allocation_uuid: UUID) -> None:
        self.delete_calls.append(allocation_uuid)


class FakeComputePoliciesApi:
    def __init__(self, client: "FakeAdminClient") -> None:
        self.client = client
        self.list_calls: list[UUID] = []
        self.select_calls: list[UUID] = []
        self.create_calls: list[tuple[UUID, Any]] = []
        self.update_calls: list[tuple[UUID, Any]] = []
        self.delete_calls: list[UUID] = []

    def compute_pool_policy_list(
        self, pool_uuid: UUID
    ) -> list[AdminComputeMemoryFloorPolicy]:
        self.list_calls.append(pool_uuid)
        return [self.client.compute_policy]

    def compute_policy_select(
        self, policy_uuid: UUID
    ) -> AdminComputeMemoryFloorPolicy:
        self.select_calls.append(policy_uuid)
        return self.client.compute_policy

    def compute_pool_policy_create(
        self,
        pool_uuid: UUID,
        body: Any,
    ) -> AdminComputeMemoryFloorPolicy:
        self.create_calls.append((pool_uuid, body))
        return self.client.compute_policy

    def compute_policy_update(
        self,
        policy_uuid: UUID,
        update: Any,
    ) -> AdminComputeMemoryFloorPolicy:
        self.update_calls.append((policy_uuid, update))
        return self.client.compute_policy

    def compute_policy_delete(self, policy_uuid: UUID) -> None:
        self.delete_calls.append(policy_uuid)


class FakeStoragePoolsApi:
    def __init__(self, client: "FakeAdminClient") -> None:
        self.client = client
        self.list_calls: int = 0
        self.select_calls: list[UUID] = []
        self.create_calls: list[Any] = []
        self.update_calls: list[tuple[UUID, Any]] = []

    def storage_pool_list(self) -> list[AdminStoragePool]:
        self.list_calls += 1
        return [self.client.storage_pool]

    def storage_pool_select(self, pool_uuid: UUID) -> AdminStoragePool:
        self.select_calls.append(pool_uuid)
        return self.client.storage_pool

    def storage_pool_create(self, body: Any) -> AdminStoragePool:
        self.create_calls.append(body)
        return self.client.storage_pool

    def storage_pool_update(self, pool_uuid: UUID, update: Any) -> AdminStoragePool:
        self.update_calls.append((pool_uuid, update))
        return self.client.storage_pool


class FakeStorageAllocationsApi:
    def __init__(self, client: "FakeAdminClient") -> None:
        self.client = client
        self.list_calls: list[UUID] = []
        self.select_calls: list[UUID] = []
        self.update_calls: list[tuple[UUID, Any]] = []
        self.delete_calls: list[UUID] = []

    def storage_pool_allocation_list(
        self, pool_uuid: UUID
    ) -> list[AdminStorageAllocation]:
        self.list_calls.append(pool_uuid)
        return [self.client.storage_allocation]

    def storage_allocation_select(
        self, allocation_uuid: UUID
    ) -> AdminStorageAllocation:
        self.select_calls.append(allocation_uuid)
        return self.client.storage_allocation

    def storage_allocation_update(
        self,
        allocation_uuid: UUID,
        update: Any,
    ) -> AdminStorageAllocation:
        self.update_calls.append((allocation_uuid, update))
        return self.client.storage_allocation

    def storage_allocation_delete(self, allocation_uuid: UUID) -> None:
        self.delete_calls.append(allocation_uuid)


class FakeStoragePoliciesApi:
    def __init__(self, client: "FakeAdminClient") -> None:
        self.client = client
        self.list_calls: list[UUID] = []
        self.select_calls: list[UUID] = []
        self.create_calls: list[tuple[UUID, Any]] = []
        self.update_calls: list[tuple[UUID, Any]] = []
        self.delete_calls: list[UUID] = []

    def storage_pool_policy_list(
        self, pool_uuid: UUID
    ) -> list[AdminStorageSizeFloorPolicy]:
        self.list_calls.append(pool_uuid)
        return [self.client.storage_policy]

    def storage_policy_select(
        self, policy_uuid: UUID
    ) -> AdminStorageSizeFloorPolicy:
        self.select_calls.append(policy_uuid)
        return self.client.storage_policy

    def storage_pool_policy_create(
        self,
        pool_uuid: UUID,
        body: Any,
    ) -> AdminStorageSizeFloorPolicy:
        self.create_calls.append((pool_uuid, body))
        return self.client.storage_policy

    def storage_policy_update(
        self,
        policy_uuid: UUID,
        update: Any,
    ) -> AdminStorageSizeFloorPolicy:
        self.update_calls.append((policy_uuid, update))
        return self.client.storage_policy

    def storage_policy_delete(self, policy_uuid: UUID) -> None:
        self.delete_calls.append(policy_uuid)


class FakeAdminClient:
    def __init__(self) -> None:
        self.identity = make_identity()
        self.compute_pool = make_compute_pool()
        self.compute_allocation = make_compute_allocation()
        self.compute_policy = make_compute_policy()
        self.storage_pool = make_storage_pool()
        self.storage_allocation = make_storage_allocation()
        self.storage_policy = make_storage_policy()
        self.admin_identity = FakeAdminIdentityApi(self)
        self.compute_pools = FakeComputePoolsApi(self)
        self.compute_allocations = FakeComputeAllocationsApi(self)
        self.compute_policies = FakeComputePoliciesApi(self)
        self.storage_pools = FakeStoragePoolsApi(self)
        self.storage_allocations = FakeStorageAllocationsApi(self)
        self.storage_policies = FakeStoragePoliciesApi(self)
        self.create_compute_allocation_calls: list[tuple[UUID, Any]] = []
        self.create_storage_allocation_calls: list[tuple[UUID, Any]] = []

    def create_compute_allocation(
        self,
        pool_uuid: UUID,
        allocation: Any,
    ) -> AdminComputeAllocation:
        self.create_compute_allocation_calls.append((pool_uuid, allocation))
        return self.compute_allocation

    def create_storage_allocation(
        self,
        pool_uuid: UUID,
        allocation: Any,
    ) -> AdminStorageAllocation:
        self.create_storage_allocation_calls.append((pool_uuid, allocation))
        return self.storage_allocation


@pytest.fixture
def config() -> ServerConfig:
    return ServerConfig(
        broker_url="http://broker.example",
        username=USERNAME,
        password=PASSWORD,
    )


@pytest.fixture
def write_config() -> ServerConfig:
    return ServerConfig(
        broker_url="http://broker.example",
        username=USERNAME,
        password=PASSWORD,
        allow_writes=True,
    )


@pytest.fixture
def fake_client() -> FakeAdminClient:
    return FakeAdminClient()


@pytest.fixture
def tools(config: ServerConfig, fake_client: FakeAdminClient) -> AdminTools:
    return AdminTools(config, lambda ignored: fake_client)
