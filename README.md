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
      "timestamp": "2026-12-29T12:37:00",
      "name": "@deepseek-ai/dsh",
      "version": "0.2.2-rc.5",
      "model": "deepseek-flash",
      "contribution": {
        "value": 100,
        "units": "%"
        }
      },
      {
      "timestamp": "2026-12-29T12:44:00",
      "name": "@deepseek-ai/dsh",
      "version": "0.2.2-rc.5",
      "model": "deepseek-flash",
      "contribution": {
        "value": 2,
        "units": "%"
        }
      },
      {
      "timestamp": "2026-12-29T13:01:00",
      "name": "@deepseek-ai/dsh",
      "version": "0.2.2-rc.5",
      "model": "deepseek-flash",
      "contribution": {
        "value": 2,
        "units": "%"
        }
      }
    ]
-->

# Calycopis-admin-tools

A Python MCP server and agent skill for the Calycopis-specific admin API of
Calycopis-broker.

The admin API is privileged and is not part of the standard IVOA
ExecutionBroker API. The server is read-only by default. Its write tools are
present only when `CALYCOPIS_ADMIN_ALLOW_WRITES` is explicitly enabled, and the
configured identity must already have the `ADMIN` authority. The standard
broker workflow is a separate project, `Calycopis-broker-tools`.

## What it provides

* A stdio MCP server exposing 12 read tools for compute and storage pools,
  allocations and policies.
* 17 opt-in write tools for identity creation, resource updates and
  allocation/policy deletion.
* JSON request bodies converted through the generated discriminators, including
  update and policy-creation variants.
* The generated `AdminClient` and its Basic/bearer authentication and allocation
  `303` handling.
* A `calycopis-admin` skill that requires read-first inspection and explicit
  user confirmation before every write.

The server handles one broker per process. The admin API is JSON-only in the
generated Python client, even though the service itself accepts YAML.

## Installation

Requirements: Python 3.11 or later, `calycopis_adminapi_client==1.0.0.dev0` and
a working MCP client. FastMCP is pinned in `pyproject.toml`.

From a clone:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install --extra-index-url https://repo.dev.uksrc.org/repository/localpypi/simple --pre -e '.[dev]'
```

Start the server with:

```bash
calycopis-admin-tools
```

The wheel is published to the UKSRC Nexus `localpypi` repository by CI. The
package version is `0.1.0.dev0` until the first release.

## Configuration

The server validates its configuration at startup and makes no network request
until a tool is called.

| Variable | Required | Meaning |
|---|---|---|
| `CALYCOPIS_BROKER_URL` | Yes | Broker base URL, shared with the standard broker tools. |
| `CALYCOPIS_ADMIN_USERNAME` | Basic auth | Admin identity user name. |
| `CALYCOPIS_ADMIN_PASSWORD` or `CALYCOPIS_ADMIN_PASSWORD_FILE` | Basic auth | Admin password, or a file containing it. |
| `CALYCOPIS_ADMIN_BEARER_TOKEN` or `CALYCOPIS_ADMIN_BEARER_TOKEN_FILE` | Bearer auth | Bearer token, or a file containing it. |
| `CALYCOPIS_ADMIN_ALLOW_WRITES` | No | Only case-insensitive `true` or `1` enables the write tools. Unset, `false` and any other value leave the server read-only. |

Use exactly one authentication mode, and either the direct value or the file form
of a secret. The configured identity must have the `ADMIN` authority; the server
does not attempt to elevate it. Credentials are never logged or returned by a
tool. A password or token file should be readable only by the server process.

An MCP client registration for a typical client looks like:

```json
{
  "mcpServers": {
    "calycopis-admin": {
      "command": "calycopis-admin-tools",
      "env": {
        "CALYCOPIS_BROKER_URL": "http://calycopis-broker:8082",
        "CALYCOPIS_ADMIN_USERNAME": "admin-user",
        "CALYCOPIS_ADMIN_PASSWORD": "replace-with-the-admin-password",
        "CALYCOPIS_ADMIN_ALLOW_WRITES": "false"
      }
    }
  }
}
```

Do not commit real credentials. For DSH, connect the same command as a stdio
MCP server through a configuration-only MCP bundle and reference secrets from
the loader or mounted files rather than copying them into a profile.

## MCP tools

The 12 read tools are always registered:

| Resource | Read tools |
|---|---|
| Compute pools | `admin_list_compute_pools`, `admin_get_compute_pool` |
| Compute allocations | `admin_list_compute_allocations`, `admin_get_compute_allocation` |
| Compute policies | `admin_list_compute_policies`, `admin_get_compute_policy` |
| Storage pools | `admin_list_storage_pools`, `admin_get_storage_pool` |
| Storage allocations | `admin_list_storage_allocations`, `admin_get_storage_allocation` |
| Storage policies | `admin_list_storage_policies`, `admin_get_storage_policy` |

When `CALYCOPIS_ADMIN_ALLOW_WRITES` is enabled, these 17 write tools are added:

| Resource | Write tools |
|---|---|
| Identity | `admin_create_identity` |
| Compute pools | `admin_create_compute_pool`, `admin_update_compute_pool` |
| Compute allocations | `admin_create_compute_allocation`, `admin_update_compute_allocation`, `admin_delete_compute_allocation` |
| Compute policies | `admin_create_compute_policy`, `admin_update_compute_policy`, `admin_delete_compute_policy` |
| Storage pools | `admin_create_storage_pool`, `admin_update_storage_pool` |
| Storage allocations | `admin_create_storage_allocation`, `admin_update_storage_allocation`, `admin_delete_storage_allocation` |
| Storage policies | `admin_create_storage_policy`, `admin_update_storage_policy`, `admin_delete_storage_policy` |

Write tools are absent, not merely denied, when the flag is off. Delete tools
are marked destructive. The list tools take the parent pool UUID and the get
tools take the resource UUID. There is no identity list or select tool in this
admin API scope.

Request and update bodies are JSON objects matching the pinned admin schema.
They are validated through the generated models' `from_dict()` methods; using
the generated Pydantic base classes directly would lose the concrete
discriminator fields. The skill's reference has examples and links to the
schema.

## Skill

The skill is in [`agents/skills/calycopis-admin/`](agents/skills/calycopis-admin/).
Copy that directory into the agent's skills root. For DSH the project-scoped
skill root is `.agents/skills`. The skill is not part of the Python wheel.

The skill requires a read before every write, explicit user confirmation for
every create, update or delete, and no bulk changes. It must not suggest a
delete without a clear user request. The server-side read-only default and write
flag are the technical controls; the skill's confirmation step is an
agent-behaviour control and does not replace restricting who can configure the
server.

## Development

```bash
pytest -q
python -m build
```

Unit tests use a local fake admin broker. The gated integration test needs a
running broker and the same `CALYCOPIS_*` configuration variables, with write
mode enabled explicitly:

```bash
CALYCOPIS_ADMIN_INTEGRATION=1 \
CALYCOPIS_ADMIN_ALLOW_WRITES=true \
  pytest -q -m integration
```

The admin API has no delete operation for identities or pools; the feature request is tracked in [uksrc/Calycopis-adminapi#8](https://github.com/uksrc/Calycopis-adminapi/issues/8). The live test
uses an existing compute pool and creates, updates and removes temporary
compute allocations and policies; it does not create permanent pool or identity
records. It adds a temporary memory-floor policy while it runs, so use a
disposable or test broker rather than a production one. CI runs the unit and
protocol tests and builds the wheel.

## Security

* The admin API can change pool capacity and policy and can delete allocations
  and policies. Only enable writes when the user intends to administer the
  broker.
* Keep the write flag off in general-purpose agent sessions.
* Do not use this skill for the standard ExecutionBroker API, multi-broker
  selection or request building.
* The server never includes authorization headers, passwords, tokens or stack
  traces in tool results.

## Licence

GPL-3.0-or-later. See [LICENSE](LICENSE). Contributions are accepted under the
Developer Certificate of Origin; see [CONTRIBUTING.md](CONTRIBUTING.md).
