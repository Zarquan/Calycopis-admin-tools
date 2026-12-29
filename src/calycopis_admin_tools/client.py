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
"""Create authenticated clients for the Calycopis admin API."""

from __future__ import annotations

from typing import Protocol

from calycopis_adminapi_client.wrappers import AdminClient

from .config import ServerConfig


class AdminClientFactory(Protocol):
    """Callable that builds a client for one request or tool call."""

    def __call__(self, config: ServerConfig) -> AdminClient: ...


def make_client(config: ServerConfig) -> AdminClient:
    """Build a fresh authenticated AdminClient for *config*."""
    if config.bearer_token is not None:
        return AdminClient(
            host=config.broker_url,
            bearer_token=config.bearer_token,
        )
    return AdminClient(
        host=config.broker_url,
        username=config.username,
        password=config.password,
    )
