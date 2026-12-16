from contextvars import ContextVar
from io import StringIO
from types import SimpleNamespace
from unittest.mock import Mock

from daphne.management.commands import runserver


def test_system_checks_do_not_leak_context_into_server(monkeypatch):
    state = ContextVar("check_state", default="server")
    command = runserver.Command(stdout=StringIO(), no_color=True)
    command.addr = "127.0.0.1"
    command.port = "8000"
    command._raw_ipv6 = False
    command.http_timeout = None
    command.websocket_handshake_timeout = 5
    command.websocket_max_message_size = None
    command.websocket_max_frame_size = None
    monkeypatch.setattr(runserver, "settings", SimpleNamespace(SETTINGS_MODULE="test"))
    monkeypatch.setattr(command, "check", lambda **kwargs: state.set("checks"))
    monkeypatch.setattr(command, "check_migrations", Mock())
    monkeypatch.setattr(command, "get_application", Mock())
    server = Mock()
    server.run.side_effect = lambda: observed.append(state.get())
    monkeypatch.setattr(command, "server_cls", Mock(return_value=server))
    observed = []

    command.inner_run(use_asgi=True, use_reloader=False)

    assert observed == ["server"]
    assert state.get() == "server"
