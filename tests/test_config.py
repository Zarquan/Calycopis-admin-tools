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
"""Configuration tests."""

from __future__ import annotations

import pytest

from calycopis_admin_tools.config import ConfigError, ServerConfig


def test_basic_authentication_from_environment() -> None:
    config = ServerConfig.from_env(
        {
            "CALYCOPIS_BROKER_URL": " http://broker.example/ ",
            "CALYCOPIS_ADMIN_USERNAME": "admin",
            "CALYCOPIS_ADMIN_PASSWORD": "secret",
        }
    )
    assert config.broker_url == "http://broker.example"
    assert config.username == "admin"
    assert config.password == "secret"
    assert config.bearer_token is None
    assert config.allow_writes is False


def test_basic_authentication_from_password_file(tmp_path) -> None:
    password_file = tmp_path / "password"
    password_file.write_text("secret\n", encoding="utf-8")
    config = ServerConfig.from_env(
        {
            "CALYCOPIS_BROKER_URL": "https://broker.example",
            "CALYCOPIS_ADMIN_USERNAME": "admin",
            "CALYCOPIS_ADMIN_PASSWORD_FILE": str(password_file),
        }
    )
    assert config.password == "secret"


def test_bearer_authentication_from_token_file(tmp_path) -> None:
    token_file = tmp_path / "token"
    token_file.write_text("token-value\n", encoding="utf-8")
    config = ServerConfig.from_env(
        {
            "CALYCOPIS_BROKER_URL": "http://broker.example",
            "CALYCOPIS_ADMIN_BEARER_TOKEN_FILE": str(token_file),
        }
    )
    assert config.bearer_token == "token-value"


def test_direct_and_file_password_conflict(tmp_path) -> None:
    password_file = tmp_path / "password"
    password_file.write_text("file-secret", encoding="utf-8")
    with pytest.raises(ConfigError) as captured:
        ServerConfig.from_env(
            {
                "CALYCOPIS_BROKER_URL": "http://broker.example",
                "CALYCOPIS_ADMIN_USERNAME": "admin",
                "CALYCOPIS_ADMIN_PASSWORD": "direct-secret",
                "CALYCOPIS_ADMIN_PASSWORD_FILE": str(password_file),
            }
        )
    assert "direct-secret" not in str(captured.value)


def test_basic_and_bearer_conflict() -> None:
    with pytest.raises(ConfigError, match="not both"):
        ServerConfig.from_env(
            {
                "CALYCOPIS_BROKER_URL": "http://broker.example",
                "CALYCOPIS_ADMIN_USERNAME": "admin",
                "CALYCOPIS_ADMIN_PASSWORD": "secret",
                "CALYCOPIS_ADMIN_BEARER_TOKEN": "token",
            }
        )


def test_missing_url() -> None:
    with pytest.raises(ConfigError, match="CALYCOPIS_BROKER_URL"):
        ServerConfig.from_env({})


def test_invalid_url() -> None:
    with pytest.raises(ConfigError, match="http or https"):
        ServerConfig.from_env(
            {
                "CALYCOPIS_BROKER_URL": "broker.example",
                "CALYCOPIS_ADMIN_USERNAME": "admin",
                "CALYCOPIS_ADMIN_PASSWORD": "secret",
            }
        )


def test_password_without_username() -> None:
    with pytest.raises(ConfigError, match="must be set together"):
        ServerConfig.from_env(
            {
                "CALYCOPIS_BROKER_URL": "http://broker.example",
                "CALYCOPIS_ADMIN_PASSWORD": "secret",
            }
        )


def test_missing_authentication() -> None:
    with pytest.raises(ConfigError, match="CALYCOPIS_ADMIN_USERNAME"):
        ServerConfig.from_env(
            {
                "CALYCOPIS_BROKER_URL": "http://broker.example",
            }
        )


def test_missing_secret_file_is_reported_without_secret(tmp_path) -> None:
    with pytest.raises(ConfigError, match="could not be read") as captured:
        ServerConfig.from_env(
            {
                "CALYCOPIS_BROKER_URL": "http://broker.example",
                "CALYCOPIS_ADMIN_USERNAME": "admin",
                "CALYCOPIS_ADMIN_PASSWORD_FILE": str(tmp_path / "missing"),
            }
        )
    assert "admin" not in str(captured.value)


@pytest.mark.parametrize("value", ["true", "TRUE", " True ", "1", " 1 "])
def test_allow_writes_true_values(value: str) -> None:
    config = ServerConfig.from_env(
        {
            "CALYCOPIS_BROKER_URL": "http://broker.example",
            "CALYCOPIS_ADMIN_USERNAME": "admin",
            "CALYCOPIS_ADMIN_PASSWORD": "secret",
            "CALYCOPIS_ADMIN_ALLOW_WRITES": value,
        }
    )
    assert config.allow_writes is True


@pytest.mark.parametrize(
    "value",
    [None, "", "false", "FALSE", "0", "yes", "on"],
)
def test_allow_writes_other_values_stay_read_only(value: str | None) -> None:
    env = {
        "CALYCOPIS_BROKER_URL": "http://broker.example",
        "CALYCOPIS_ADMIN_USERNAME": "admin",
        "CALYCOPIS_ADMIN_PASSWORD": "secret",
    }
    if value is not None:
        env["CALYCOPIS_ADMIN_ALLOW_WRITES"] = value
    config = ServerConfig.from_env(env)
    assert config.allow_writes is False
