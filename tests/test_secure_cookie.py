"""The session cookie travels only over HTTPS when the deployment asks for it (item 84)."""

import pytest

import config


@pytest.mark.parametrize(("value", "expected"), [(None, False), ("", False), ("1", True)])
def test_secure_cookie_follows_the_environment(monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv("SESSION_COOKIE_SECURE", raising=False)
    else:
        monkeypatch.setenv("SESSION_COOKIE_SECURE", value)
    assert config.load()["SESSION_COOKIE_SECURE"] is expected
