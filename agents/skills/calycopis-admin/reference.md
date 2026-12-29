<!--
  <meta:header>
    <meta:licence>
      Copyright (c) 2026, University of Manchester (http://www.manchester.ac.uk/)

      This information is free software: you can redistribute it and/or modify
      it under the terms of the GNU General Public License as published by
      the Free Software Foundation, either version 3 of the License, or
      (at your option) any later version.

      This information is distributed in the hope that it will be useful,
      but WITHOUT ANY WARRANTY; without even the implied warranty of
      MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
      GNU General Public License for more details.

      You should have received a copy of the GNU General Public License
      along with this program.  If not, see <http://www.gnu.org/licenses/>.
    </meta:licence>
  </meta:header>

  AIMetrics: [
      {
      "timestamp": "2026-12-29T12:48:00",
      "name": "@deepseek-ai/dsh",
      "version": "0.2.2-rc.5",
      "model": "deepseek-flash",
      "contribution": {
        "value": 100,
        "units": "%"
        }
      }
    ]
-->

# Calycopis admin tools reference

## Server configuration

| Variable | Meaning |
|---|---|
| `CALYCOPIS_BROKER_URL` | Broker base URL, shared with the standard broker tools. |
| `CALYCOPIS_ADMIN_USERNAME` | Admin identity for Basic authentication. |
| `CALYCOPIS_ADMIN_PASSWORD` or `CALYCOPIS_ADMIN_PASSWORD_FILE` | Password for Basic authentication. |
| `CALYCOPIS_ADMIN_BEARER_TOKEN` or `CALYCOPIS_ADMIN_BEARER_TOKEN_FILE` | Alternative bearer authentication. |
| `CALYCOPIS_ADMIN_ALLOW_WRITES` | Case-insensitive `true` or `1` enables write tools; anything else, including unset, is read-only. |

Use one authentication mode and one value/file form of each secret. The admin
identity must have `ADMIN` authority. The server makes no network call until a
tool is called.

## Tool contract

Read tools take the parent `pool_uuid` for list operations and the resource UUID
for get operations:

| Tool | Inputs |
|---|---|
| `admin_list_compute_pools` | None. |
| `admin_get_compute_pool` | `pool_uuid`. |
| `admin_list_compute_allocations` | `pool_uuid`. |
| `admin_get_compute_allocation` | `allocation_uuid`. |
| `admin_list_compute_policies` | `pool_uuid`. |
| `admin_get_compute_policy` | `policy_uuid`. |
| `admin_list_storage_pools` | None. |
| `admin_get_storage_pool` | `pool_uuid`. |
| `admin_list_storage_allocations` | `pool_uuid`. |
| `admin_get_storage_allocation` | `allocation_uuid`. |
| `admin_list_storage_policies` | `pool_uuid`. |
| `admin_get_storage_policy` | `policy_uuid`. |

Write tools (present only when write mode is enabled):

| Tool | Inputs |
|---|---|
| `admin_create_identity` | `body`: AdminIdentityCreate JSON. |
| `admin_create_compute_pool` | `body`: AdminComputePoolCreate JSON. |
| `admin_update_compute_pool` | `pool_uuid`, `update`: AdminUpdate JSON. |
| `admin_create_compute_allocation` | `pool_uuid`, `body`: AdminComputeAllocationCreate JSON. |
| `admin_update_compute_allocation` | `allocation_uuid`, `update`: AdminUpdate JSON. |
| `admin_delete_compute_allocation` | `allocation_uuid`. |
| `admin_create_compute_policy` | `pool_uuid`, `body`: AdminComputePolicyCreate JSON. |
| `admin_update_compute_policy` | `policy_uuid`, `update`: AdminUpdate JSON. |
| `admin_delete_compute_policy` | `policy_uuid`. |
| `admin_create_storage_pool` | `body`: AdminStoragePoolCreate JSON. |
| `admin_update_storage_pool` | `pool_uuid`, `update`: AdminUpdate JSON. |
| `admin_create_storage_allocation` | `pool_uuid`, `body`: AdminStorageAllocationCreate JSON. |
| `admin_update_storage_allocation` | `allocation_uuid`, `update`: AdminUpdate JSON. |
| `admin_delete_storage_allocation` | `allocation_uuid`. |
| `admin_create_storage_policy` | `pool_uuid`, `body`: AdminStoragePolicyCreate JSON. |
| `admin_update_storage_policy` | `policy_uuid`, `update`: AdminUpdate JSON. |
| `admin_delete_storage_policy` | `policy_uuid`. |

The server accepts JSON only, even though the service accepts YAML. Deletion
returns `{"deleted": true, "resource": ..., "uuid": ...}`. Allocation creation
follows the `303` response and returns the created allocation.

## Create examples

Identity:

```json
{
  "username": "local-user",
  "password": "replace-with-the-password"
}
```

Compute pool:

```json
{
  "name": "example-compute-pool",
  "description": "An example compute pool."
}
```

Compute allocation:

```json
{
  "cores": 1,
  "memory": 1,
  "start": "2026-12-30T00:00:00Z",
  "end": "2027-01-30T00:00:00Z"
}
```

Compute policy:

```json
{
  "kind": "memory-floor",
  "name": "floor-128",
  "minimumMemory": 128
}
```

Storage pool:

```json
{
  "name": "example-storage-pool",
  "storageClass": "VOLUME"
}
```

Storage allocation:

```json
{
  "size": 100,
  "start": "2026-12-30T00:00:00Z",
  "end": "2027-01-30T00:00:00Z"
}
```

Storage policy:

```json
{
  "kind": "size-floor",
  "name": "floor-10",
  "minimumSize": 10
}
```

Policy create kinds are `memory-floor`, `memory-ceiling`, `owner` and
`time-window` for compute, and `size-floor`, `size-ceiling`, `owner` and
`time-window` for storage. Their JSON fields are the camelCase names from the
schema, such as `minimumMemory`, `maximumMemory`, `minimumSize`, `maximumSize`,
`startHour` and `endHour`.

## Update examples

Update requests use `AdminUpdate` JSON and must use the kind for the target
resource:

```json
{
  "kind": "uri:compute-pool-update",
  "priority": 20,
  "enabled": false
}
```

```json
{
  "kind": "uri:compute-allocation-update",
  "cores": 2,
  "memory": 4,
  "start": "2026-12-30T00:00:00Z",
  "end": "2027-01-30T00:00:00Z"
}
```

```json
{
  "kind": "uri:compute-memory-floor-policy-update",
  "name": "floor-256",
  "minimumMemory": 256
}
```

The policy update kinds are `uri:compute-memory-floor-policy-update`,
`uri:compute-memory-ceiling-policy-update`, `uri:compute-owner-policy-update`,
`uri:compute-time-window-policy-update`, and the storage equivalents
`uri:storage-size-floor-policy-update`, `uri:storage-size-ceiling-policy-update`,
`uri:storage-owner-policy-update` and `uri:storage-time-window-policy-update`.
Update bodies require the fields the concrete model marks required; for
allocations that includes cores/memory or size.

## Resources and limitations

The admin API has no identity list or select operation and no delete operation
for identities or pools. Do not promise to remove those resources. Read a pool
and its current allocations/policies before proposing a change. Deletes are
destructive and require a clear user request.

## Errors

Expected API and validation failures are returned as MCP tool errors whose text
is JSON, for example:

```json
{
  "error": {
    "kind": "api-error",
    "status": 400,
    "type": "urn:ivoa:calycopis:error:example",
    "title": "Bad Request",
    "detail": "...",
    "messages": []
  }
}
```

Other kinds are `configuration-error`, `validation-error`, `timeout`,
`http-error` and `transport-error`. Validation errors omit raw request input so
a password or token is not echoed. Do not retry a write after an ambiguous
network failure; read the affected resource first.

The schema is
[calycopis-adminapi.yaml](https://github.com/uksrc/Calycopis-adminapi/blob/main/schema/v1.0/calycopis-adminapi.yaml).
