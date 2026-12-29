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
#     "timestamp": "2026-12-29T12:41:00",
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
"""Operations exposed by the admin MCP server."""

from __future__ import annotations

import json
from typing import Any, Mapping
from uuid import UUID

from calycopis_adminapi_client.models import (
    AdminComputeAllocationCreate,
    AdminComputePolicyCreate,
    AdminComputePoolCreate,
    AdminIdentityCreate,
    AdminStorageAllocationCreate,
    AdminStoragePolicyCreate,
    AdminStoragePoolCreate,
    AdminUpdate,
)

from .client import AdminClientFactory, make_client
from .config import ServerConfig


def _model_to_dict(model: Any) -> dict[str, Any]:
    """Return a JSON-serialisable dictionary for a generated model."""
    if hasattr(model, "to_json"):
        decoded = json.loads(model.to_json())
        if isinstance(decoded, dict):
            return decoded
    if hasattr(model, "to_dict"):
        decoded = model.to_dict()
        if isinstance(decoded, dict):
            return decoded
    raise TypeError(f"Object of type {type(model).__name__} is not JSON-serialisable")


def _models_to_list(models: Any) -> list[dict[str, Any]]:
    return [_model_to_dict(model) for model in (models or [])]


def _parse(model_type: Any, body: Mapping[str, Any]) -> Any:
    if not isinstance(body, Mapping):
        raise ValueError("request body must be a JSON object")
    return model_type.from_dict(dict(body))


def _deleted(uuid: UUID, resource: str) -> dict[str, Any]:
    return {
        "deleted": True,
        "resource": resource,
        "uuid": str(uuid),
    }


class AdminTools:
    """Implementation of the MCP tools for one broker's admin API."""

    def __init__(
        self,
        config: ServerConfig,
        client_factory: AdminClientFactory = make_client,
    ) -> None:
        self.config = config
        self._client_factory = client_factory

    def _client(self):
        return self._client_factory(self.config)

    # Read-only tools.

    def list_compute_pools(self) -> list[dict[str, Any]]:
        client = self._client()
        return _models_to_list(client.compute_pools.compute_pool_list())

    def get_compute_pool(self, pool_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        return _model_to_dict(client.compute_pools.compute_pool_select(pool_uuid))

    def list_compute_allocations(self, pool_uuid: UUID) -> list[dict[str, Any]]:
        client = self._client()
        return _models_to_list(
            client.compute_allocations.compute_pool_allocation_list(pool_uuid)
        )

    def get_compute_allocation(self, allocation_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        return _model_to_dict(
            client.compute_allocations.compute_allocation_select(allocation_uuid)
        )

    def list_compute_policies(self, pool_uuid: UUID) -> list[dict[str, Any]]:
        client = self._client()
        return _models_to_list(
            client.compute_policies.compute_pool_policy_list(pool_uuid)
        )

    def get_compute_policy(self, policy_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        return _model_to_dict(
            client.compute_policies.compute_policy_select(policy_uuid)
        )

    def list_storage_pools(self) -> list[dict[str, Any]]:
        client = self._client()
        return _models_to_list(client.storage_pools.storage_pool_list())

    def get_storage_pool(self, pool_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        return _model_to_dict(client.storage_pools.storage_pool_select(pool_uuid))

    def list_storage_allocations(self, pool_uuid: UUID) -> list[dict[str, Any]]:
        client = self._client()
        return _models_to_list(
            client.storage_allocations.storage_pool_allocation_list(pool_uuid)
        )

    def get_storage_allocation(self, allocation_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        return _model_to_dict(
            client.storage_allocations.storage_allocation_select(allocation_uuid)
        )

    def list_storage_policies(self, pool_uuid: UUID) -> list[dict[str, Any]]:
        client = self._client()
        return _models_to_list(
            client.storage_policies.storage_pool_policy_list(pool_uuid)
        )

    def get_storage_policy(self, policy_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        return _model_to_dict(
            client.storage_policies.storage_policy_select(policy_uuid)
        )

    # Write tools.

    def create_identity(self, body: Mapping[str, Any]) -> dict[str, Any]:
        client = self._client()
        result = client.admin_identity.admin_identity_create(
            _parse(AdminIdentityCreate, body)
        )
        return _model_to_dict(result)

    def create_compute_pool(self, body: Mapping[str, Any]) -> dict[str, Any]:
        client = self._client()
        result = client.compute_pools.compute_pool_create(
            _parse(AdminComputePoolCreate, body)
        )
        return _model_to_dict(result)

    def update_compute_pool(
        self,
        pool_uuid: UUID,
        update: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.compute_pools.compute_pool_update(
            pool_uuid,
            _parse(AdminUpdate, update),
        )
        return _model_to_dict(result)

    def create_compute_allocation(
        self,
        pool_uuid: UUID,
        body: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.create_compute_allocation(
            pool_uuid,
            _parse(AdminComputeAllocationCreate, body),
        )
        return _model_to_dict(result)

    def update_compute_allocation(
        self,
        allocation_uuid: UUID,
        update: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.compute_allocations.compute_allocation_update(
            allocation_uuid,
            _parse(AdminUpdate, update),
        )
        return _model_to_dict(result)

    def delete_compute_allocation(self, allocation_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        client.compute_allocations.compute_allocation_delete(allocation_uuid)
        return _deleted(allocation_uuid, "compute-allocation")

    def create_compute_policy(
        self,
        pool_uuid: UUID,
        body: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.compute_policies.compute_pool_policy_create(
            pool_uuid,
            _parse(AdminComputePolicyCreate, body),
        )
        return _model_to_dict(result)

    def update_compute_policy(
        self,
        policy_uuid: UUID,
        update: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.compute_policies.compute_policy_update(
            policy_uuid,
            _parse(AdminUpdate, update),
        )
        return _model_to_dict(result)

    def delete_compute_policy(self, policy_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        client.compute_policies.compute_policy_delete(policy_uuid)
        return _deleted(policy_uuid, "compute-policy")

    def create_storage_pool(self, body: Mapping[str, Any]) -> dict[str, Any]:
        client = self._client()
        result = client.storage_pools.storage_pool_create(
            _parse(AdminStoragePoolCreate, body)
        )
        return _model_to_dict(result)

    def update_storage_pool(
        self,
        pool_uuid: UUID,
        update: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.storage_pools.storage_pool_update(
            pool_uuid,
            _parse(AdminUpdate, update),
        )
        return _model_to_dict(result)

    def create_storage_allocation(
        self,
        pool_uuid: UUID,
        body: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.create_storage_allocation(
            pool_uuid,
            _parse(AdminStorageAllocationCreate, body),
        )
        return _model_to_dict(result)

    def update_storage_allocation(
        self,
        allocation_uuid: UUID,
        update: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.storage_allocations.storage_allocation_update(
            allocation_uuid,
            _parse(AdminUpdate, update),
        )
        return _model_to_dict(result)

    def delete_storage_allocation(self, allocation_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        client.storage_allocations.storage_allocation_delete(allocation_uuid)
        return _deleted(allocation_uuid, "storage-allocation")

    def create_storage_policy(
        self,
        pool_uuid: UUID,
        body: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.storage_policies.storage_pool_policy_create(
            pool_uuid,
            _parse(AdminStoragePolicyCreate, body),
        )
        return _model_to_dict(result)

    def update_storage_policy(
        self,
        policy_uuid: UUID,
        update: Mapping[str, Any],
    ) -> dict[str, Any]:
        client = self._client()
        result = client.storage_policies.storage_policy_update(
            policy_uuid,
            _parse(AdminUpdate, update),
        )
        return _model_to_dict(result)

    def delete_storage_policy(self, policy_uuid: UUID) -> dict[str, Any]:
        client = self._client()
        client.storage_policies.storage_policy_delete(policy_uuid)
        return _deleted(policy_uuid, "storage-policy")
