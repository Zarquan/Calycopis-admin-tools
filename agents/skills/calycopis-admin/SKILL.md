---
name: calycopis-admin
description: Use when inspecting or administering Calycopis broker compute and storage pools, allocations and policies, or creating local identities through the calycopis-admin MCP server. Read-only by default; every write requires explicit user confirmation.
---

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

# Calycopis admin

Use the `calycopis-admin` MCP tools to inspect and, only when enabled, change
the Calycopis-specific admin resources of one broker. This is not the standard
IVOA ExecutionBroker API and not the `calycopis-broker` skill.

The configured identity must have the `ADMIN` authority. The server does not
elevate an identity; the broker enforces access.

## Check the mode first

The server is read-only by default. If the write tools are absent, write mode is
disabled; tell the user and do not try to work around it through another tool or
direct API.

Read tools cover the existing pools, allocations and policies. There is no
identity list or select tool, and there is no delete operation for pools or
identities.

## Tools

The always-available read tools are:

* `admin_list_compute_pools`, `admin_get_compute_pool`
* `admin_list_compute_allocations`, `admin_get_compute_allocation`
* `admin_list_compute_policies`, `admin_get_compute_policy`
* `admin_list_storage_pools`, `admin_get_storage_pool`
* `admin_list_storage_allocations`, `admin_get_storage_allocation`
* `admin_list_storage_policies`, `admin_get_storage_policy`

When write mode is enabled, the additional write tools are:

* `admin_create_identity`
* `admin_create_compute_pool`, `admin_update_compute_pool`
* `admin_create_compute_allocation`, `admin_update_compute_allocation`,
  `admin_delete_compute_allocation`
* `admin_create_compute_policy`, `admin_update_compute_policy`,
  `admin_delete_compute_policy`
* `admin_create_storage_pool`, `admin_update_storage_pool`
* `admin_create_storage_allocation`, `admin_update_storage_allocation`,
  `admin_delete_storage_allocation`
* `admin_create_storage_policy`, `admin_update_storage_policy`,
  `admin_delete_storage_policy`

## Read-first workflow for writes

1. Read the parent pool, allocation or policy and any current values that the
   user is asking to change.
2. State the exact resource, proposed change and expected effect. For a delete,
   say clearly what will be removed and whether dependent use may be affected.
3. Wait for the user's explicit confirmation of that exact change.
4. Call one write tool. Do not batch multiple writes into an unconfirmed plan.
5. Re-read the affected resource and report the result. If a call failed
   ambiguously, re-read the resource before deciding anything else.

Use `AdminUpdate.from_dict`-compatible JSON for updates; the update `kind` must
match the resource. Use the correct policy `kind` when creating a policy.
Allocation creation follows the admin API's `303` redirect and returns the
created allocation.

## Safety

* Never create an identity unless the user explicitly asks for one. Treat its
  password as a secret and never echo it in a response or a tool argument.
* Never delete an allocation or policy without a clear user request and a read
  of the affected resource first.
* Do not perform bulk changes, bulk deletes or speculative cleanup.
* Do not create permanent pools or identities merely to test a workflow. There
  is no API delete for those resources.
* Report API problem details and validation errors; do not retry a write blindly.
* Do not use this skill for the standard ExecutionBroker API, multi-broker
  selection or request building.

See [reference.md](reference.md) for configuration, request examples, policy
kinds, update kinds and error details.
