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
#     "timestamp": "2026-12-29T12:42:00",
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
"""FastMCP server registration for the admin tools."""

from __future__ import annotations

from typing import Any, Callable
from uuid import UUID

from fastmcp import FastMCP

from .client import AdminClientFactory, make_client
from .config import ServerConfig
from .errors import to_tool_error
from .tools import AdminTools
from .version import __version__

READ_ONLY = {"readOnlyHint": True}
WRITE = {"readOnlyHint": False}
DELETE = {"readOnlyHint": False, "destructiveHint": True}
READ_TOOL_NAMES = (
    "admin_list_compute_pools",
    "admin_get_compute_pool",
    "admin_list_compute_allocations",
    "admin_get_compute_allocation",
    "admin_list_compute_policies",
    "admin_get_compute_policy",
    "admin_list_storage_pools",
    "admin_get_storage_pool",
    "admin_list_storage_allocations",
    "admin_get_storage_allocation",
    "admin_list_storage_policies",
    "admin_get_storage_policy",
)
WRITE_TOOL_NAMES = (
    "admin_create_identity",
    "admin_create_compute_pool",
    "admin_update_compute_pool",
    "admin_create_compute_allocation",
    "admin_update_compute_allocation",
    "admin_delete_compute_allocation",
    "admin_create_compute_policy",
    "admin_update_compute_policy",
    "admin_delete_compute_policy",
    "admin_create_storage_pool",
    "admin_update_storage_pool",
    "admin_create_storage_allocation",
    "admin_update_storage_allocation",
    "admin_delete_storage_allocation",
    "admin_create_storage_policy",
    "admin_update_storage_policy",
    "admin_delete_storage_policy",
)
TOOL_NAMES = READ_TOOL_NAMES + WRITE_TOOL_NAMES
SERVER_INSTRUCTIONS = (
    "Tools for the Calycopis broker admin API. Read-only by default; write "
    "tools exist only when explicitly enabled and the identity must have ADMIN "
    "authority. Use the calycopis-admin skill. Read before every write and "
    "confirm every create, update and delete with the user."
)


def _invoke(call: Callable[[], Any]) -> Any:
    try:
        return call()
    except Exception as error:
        raise to_tool_error(error) from None


def build_server(
    tools: AdminTools,
    allow_writes: bool = False,
    version: str = __version__,
) -> FastMCP:
    """Build the FastMCP server around an implementation object."""
    mcp = FastMCP(
        name="calycopis-admin",
        instructions=SERVER_INSTRUCTIONS,
        version=version,
        mask_error_details=False,
    )

    # Always-available read tools.

    @mcp.tool(
        name="admin_list_compute_pools",
        description="List all compute pools.",
        annotations=READ_ONLY,
    )
    def admin_list_compute_pools() -> list[dict[str, Any]]:
        return _invoke(lambda: tools.list_compute_pools())

    @mcp.tool(
        name="admin_get_compute_pool",
        description="Read a compute pool by UUID.",
        annotations=READ_ONLY,
    )
    def admin_get_compute_pool(pool_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.get_compute_pool(pool_uuid))

    @mcp.tool(
        name="admin_list_compute_allocations",
        description="List compute allocations belonging to one pool.",
        annotations=READ_ONLY,
    )
    def admin_list_compute_allocations(pool_uuid: UUID) -> list[dict[str, Any]]:
        return _invoke(lambda: tools.list_compute_allocations(pool_uuid))

    @mcp.tool(
        name="admin_get_compute_allocation",
        description="Read a compute allocation by UUID.",
        annotations=READ_ONLY,
    )
    def admin_get_compute_allocation(allocation_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.get_compute_allocation(allocation_uuid))

    @mcp.tool(
        name="admin_list_compute_policies",
        description="List compute policies belonging to one pool.",
        annotations=READ_ONLY,
    )
    def admin_list_compute_policies(pool_uuid: UUID) -> list[dict[str, Any]]:
        return _invoke(lambda: tools.list_compute_policies(pool_uuid))

    @mcp.tool(
        name="admin_get_compute_policy",
        description="Read a compute policy by UUID.",
        annotations=READ_ONLY,
    )
    def admin_get_compute_policy(policy_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.get_compute_policy(policy_uuid))

    @mcp.tool(
        name="admin_list_storage_pools",
        description="List all storage pools.",
        annotations=READ_ONLY,
    )
    def admin_list_storage_pools() -> list[dict[str, Any]]:
        return _invoke(lambda: tools.list_storage_pools())

    @mcp.tool(
        name="admin_get_storage_pool",
        description="Read a storage pool by UUID.",
        annotations=READ_ONLY,
    )
    def admin_get_storage_pool(pool_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.get_storage_pool(pool_uuid))

    @mcp.tool(
        name="admin_list_storage_allocations",
        description="List storage allocations belonging to one pool.",
        annotations=READ_ONLY,
    )
    def admin_list_storage_allocations(pool_uuid: UUID) -> list[dict[str, Any]]:
        return _invoke(lambda: tools.list_storage_allocations(pool_uuid))

    @mcp.tool(
        name="admin_get_storage_allocation",
        description="Read a storage allocation by UUID.",
        annotations=READ_ONLY,
    )
    def admin_get_storage_allocation(allocation_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.get_storage_allocation(allocation_uuid))

    @mcp.tool(
        name="admin_list_storage_policies",
        description="List storage policies belonging to one pool.",
        annotations=READ_ONLY,
    )
    def admin_list_storage_policies(pool_uuid: UUID) -> list[dict[str, Any]]:
        return _invoke(lambda: tools.list_storage_policies(pool_uuid))

    @mcp.tool(
        name="admin_get_storage_policy",
        description="Read a storage policy by UUID.",
        annotations=READ_ONLY,
    )
    def admin_get_storage_policy(policy_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.get_storage_policy(policy_uuid))

    if not allow_writes:
        return mcp

    # Opt-in write tools.

    @mcp.tool(
        name="admin_create_identity",
        description=(
            "Create a local identity from an AdminIdentityCreate JSON body. "
            "Requires an ADMIN identity."
        ),
        annotations=WRITE,
    )
    def admin_create_identity(body: dict[str, Any]) -> dict[str, Any]:
        return _invoke(lambda: tools.create_identity(body))

    @mcp.tool(
        name="admin_create_compute_pool",
        description="Create a compute pool from an AdminComputePoolCreate JSON body.",
        annotations=WRITE,
    )
    def admin_create_compute_pool(body: dict[str, Any]) -> dict[str, Any]:
        return _invoke(lambda: tools.create_compute_pool(body))

    @mcp.tool(
        name="admin_update_compute_pool",
        description="Apply an AdminUpdate JSON body to a compute pool.",
        annotations=WRITE,
    )
    def admin_update_compute_pool(
        pool_uuid: UUID,
        update: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(lambda: tools.update_compute_pool(pool_uuid, update))

    @mcp.tool(
        name="admin_create_compute_allocation",
        description=(
            "Create a compute allocation under a pool from an "
            "AdminComputeAllocationCreate JSON body. Follows the allocation "
            "creation redirect."
        ),
        annotations=WRITE,
    )
    def admin_create_compute_allocation(
        pool_uuid: UUID,
        body: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.create_compute_allocation(pool_uuid, body)
        )

    @mcp.tool(
        name="admin_update_compute_allocation",
        description="Apply an AdminUpdate JSON body to a compute allocation.",
        annotations=WRITE,
    )
    def admin_update_compute_allocation(
        allocation_uuid: UUID,
        update: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.update_compute_allocation(allocation_uuid, update)
        )

    @mcp.tool(
        name="admin_delete_compute_allocation",
        description="Delete a compute allocation by UUID.",
        annotations=DELETE,
    )
    def admin_delete_compute_allocation(
        allocation_uuid: UUID,
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.delete_compute_allocation(allocation_uuid)
        )

    @mcp.tool(
        name="admin_create_compute_policy",
        description=(
            "Create a compute policy from an AdminComputePolicyCreate JSON "
            "body; the policy kind selects the concrete variant."
        ),
        annotations=WRITE,
    )
    def admin_create_compute_policy(
        pool_uuid: UUID,
        body: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(lambda: tools.create_compute_policy(pool_uuid, body))

    @mcp.tool(
        name="admin_update_compute_policy",
        description="Apply an AdminUpdate JSON body to a compute policy.",
        annotations=WRITE,
    )
    def admin_update_compute_policy(
        policy_uuid: UUID,
        update: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.update_compute_policy(policy_uuid, update)
        )

    @mcp.tool(
        name="admin_delete_compute_policy",
        description="Delete a compute policy by UUID.",
        annotations=DELETE,
    )
    def admin_delete_compute_policy(policy_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.delete_compute_policy(policy_uuid))

    @mcp.tool(
        name="admin_create_storage_pool",
        description="Create a storage pool from an AdminStoragePoolCreate JSON body.",
        annotations=WRITE,
    )
    def admin_create_storage_pool(body: dict[str, Any]) -> dict[str, Any]:
        return _invoke(lambda: tools.create_storage_pool(body))

    @mcp.tool(
        name="admin_update_storage_pool",
        description="Apply an AdminUpdate JSON body to a storage pool.",
        annotations=WRITE,
    )
    def admin_update_storage_pool(
        pool_uuid: UUID,
        update: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(lambda: tools.update_storage_pool(pool_uuid, update))

    @mcp.tool(
        name="admin_create_storage_allocation",
        description=(
            "Create a storage allocation under a pool from an "
            "AdminStorageAllocationCreate JSON body. Follows the allocation "
            "creation redirect."
        ),
        annotations=WRITE,
    )
    def admin_create_storage_allocation(
        pool_uuid: UUID,
        body: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.create_storage_allocation(pool_uuid, body)
        )

    @mcp.tool(
        name="admin_update_storage_allocation",
        description="Apply an AdminUpdate JSON body to a storage allocation.",
        annotations=WRITE,
    )
    def admin_update_storage_allocation(
        allocation_uuid: UUID,
        update: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.update_storage_allocation(allocation_uuid, update)
        )

    @mcp.tool(
        name="admin_delete_storage_allocation",
        description="Delete a storage allocation by UUID.",
        annotations=DELETE,
    )
    def admin_delete_storage_allocation(
        allocation_uuid: UUID,
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.delete_storage_allocation(allocation_uuid)
        )

    @mcp.tool(
        name="admin_create_storage_policy",
        description=(
            "Create a storage policy from an AdminStoragePolicyCreate JSON "
            "body; the policy kind selects the concrete variant."
        ),
        annotations=WRITE,
    )
    def admin_create_storage_policy(
        pool_uuid: UUID,
        body: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(lambda: tools.create_storage_policy(pool_uuid, body))

    @mcp.tool(
        name="admin_update_storage_policy",
        description="Apply an AdminUpdate JSON body to a storage policy.",
        annotations=WRITE,
    )
    def admin_update_storage_policy(
        policy_uuid: UUID,
        update: dict[str, Any],
    ) -> dict[str, Any]:
        return _invoke(
            lambda: tools.update_storage_policy(policy_uuid, update)
        )

    @mcp.tool(
        name="admin_delete_storage_policy",
        description="Delete a storage policy by UUID.",
        annotations=DELETE,
    )
    def admin_delete_storage_policy(policy_uuid: UUID) -> dict[str, Any]:
        return _invoke(lambda: tools.delete_storage_policy(policy_uuid))

    return mcp


def create_server(
    config: ServerConfig | None = None,
    client_factory: AdminClientFactory | None = None,
) -> FastMCP:
    """Create the server, loading configuration from the environment by default."""
    if config is None:
        config = ServerConfig.from_env()
    if client_factory is None:
        client_factory = make_client
    return build_server(
        AdminTools(config, client_factory),
        allow_writes=config.allow_writes,
    )
