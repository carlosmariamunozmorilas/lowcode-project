"""Make webhook addresses must be https (to-do item 70, Bandit finding B9).

urlopen() accepts any kind of address (http, file, ...). The addresses come only
from the server's environment, but a mistyped http:// would send the signed
announcements unencrypted, with no warning."""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402


def set_env(monkeypatch, data_loaded, actions):
    monkeypatch.setenv("MAKE_WEBHOOK_DATA_LOADED", data_loaded)
    monkeypatch.setenv("MAKE_WEBHOOK_ACTIONS", actions)


def test_https_addresses_are_used(monkeypatch):
    set_env(monkeypatch, "https://hook.example/d", "https://hook.example/a")
    hooks = config.make_webhooks()
    assert hooks["data.loaded"] == "https://hook.example/d"
    assert hooks["action.approved"] == "https://hook.example/a"


def test_other_addresses_are_left_out_with_a_warning(monkeypatch, caplog):
    set_env(monkeypatch, "http://hook.example/d", "file:///etc/passwd")
    with caplog.at_level(logging.WARNING):
        hooks = config.make_webhooks()
    assert hooks == {}
    assert "MAKE_WEBHOOK_DATA_LOADED" in caplog.text
    assert "MAKE_WEBHOOK_ACTIONS" in caplog.text
    assert "hook.example" not in caplog.text  # the address itself is not logged


def test_one_bad_address_does_not_drop_the_good_one(monkeypatch):
    set_env(monkeypatch, "https://hook.example/d", "http://hook.example/a")
    assert config.make_webhooks() == {"data.loaded": "https://hook.example/d"}


def test_the_scheme_check_ignores_case_and_spaces(monkeypatch):
    set_env(monkeypatch, "  HTTPS://hook.example/d ", "https://hook.example/a")
    assert config.make_webhooks()["data.loaded"] == "HTTPS://hook.example/d"
