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
#     "timestamp": "2026-12-29T12:40:00",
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
"""Translate admin client and validation failures into MCP tool errors."""

from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError

from calycopis_adminapi_client import ApiException
from fastmcp.exceptions import ToolError

from .config import ConfigError


def _body_mapping(body: Any) -> dict[str, Any] | None:
    if isinstance(body, bytes):
        body = body.decode("utf-8", errors="replace")
    if not isinstance(body, str) or not body.strip():
        return None
    try:
        decoded = json.loads(body)
    except json.JSONDecodeError:
        return None
    if isinstance(decoded, dict):
        return decoded
    return None


def _problem_payload(error: ApiException) -> dict[str, Any]:
    body = _body_mapping(getattr(error, "body", None))
    payload: dict[str, Any] = {
        "kind": "api-error",
        "status": getattr(error, "status", None),
    }
    if body is not None:
        for key in ("type", "title", "status", "detail", "instance", "messages"):
            if key in body:
                payload[key] = body[key]
    else:
        reason = getattr(error, "reason", None)
        if reason:
            payload["detail"] = reason
        else:
            payload["detail"] = str(error)
    return {"error": payload}


def _validation_payload(error: ValueError) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    errors_method = getattr(error, "errors", None)
    if callable(errors_method):
        for issue in errors_method():
            safe: dict[str, Any] = {}
            for key in ("type", "loc", "msg"):
                if key in issue:
                    safe[key] = issue[key]
            issues.append(safe)
    payload: dict[str, Any] = {
        "kind": "validation-error",
        "detail": "request validation failed",
    }
    if issues:
        payload["issues"] = issues
    return {"error": payload}


def to_tool_error(error: BaseException) -> ToolError:
    """Build an MCP ToolError with a stable, safe JSON payload."""
    if isinstance(error, ToolError):
        return error

    if isinstance(error, ApiException):
        payload = _problem_payload(error)
    elif isinstance(error, HTTPError):
        payload = {
            "error": {
                "kind": "http-error",
                "status": error.code,
                "title": error.reason,
                "detail": str(error),
            }
        }
    elif isinstance(error, URLError):
        payload = {
            "error": {
                "kind": "transport-error",
                "detail": str(error.reason),
            }
        }
    elif isinstance(error, ConfigError):
        payload = {
            "error": {
                "kind": "configuration-error",
                "detail": str(error),
            }
        }
    elif isinstance(error, TimeoutError):
        payload = {
            "error": {
                "kind": "timeout",
                "detail": str(error),
            }
        }
    elif isinstance(error, ValueError):
        payload = _validation_payload(error)
    else:
        payload = {
            "error": {
                "kind": "unexpected-error",
                "type": type(error).__name__,
                "detail": str(error),
            }
        }

    message = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return ToolError(message)
