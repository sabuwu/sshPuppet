from unittest.mock import Mock

import pytest

from sshpuppet.config import Configs
from sshpuppet.ssh import Ssh


def configure_ssh(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Configs, "get_machine_ip", staticmethod(lambda: "192.0.2.10"))
    monkeypatch.setattr(Configs, "get_username", staticmethod(lambda: "ssh-user"))


def test_run_ssh_uses_username_and_password_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    configure_ssh(monkeypatch)
    monkeypatch.setenv("USER_PASSWORD", "configured-password")
    client = Mock()
    stdout = Mock()
    stdout.read.return_value = b"ok"
    stdout.channel.recv_exit_status.return_value = 0
    stderr = Mock()
    stderr.read.return_value = b""
    client.exec_command.return_value = (Mock(), stdout, stderr)
    monkeypatch.setattr("sshpuppet.ssh.miko.SSHClient", Mock(return_value=client))

    result = Ssh().run_ssh("test-command")

    assert result == "ok"
    client.connect.assert_called_once_with(
        "192.0.2.10",
        username="ssh-user",
        password="configured-password",
        timeout=5,
    )
    client.exec_command.assert_called_once_with("test-command")
    client.close.assert_called_once()


def test_run_ssh_raises_when_remote_command_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    configure_ssh(monkeypatch)
    monkeypatch.setenv("USER_PASSWORD", "configured-password")
    client = Mock()
    stdout = Mock()
    stdout.read.return_value = b""
    stdout.channel.recv_exit_status.return_value = 1
    stderr = Mock()
    stderr.read.return_value = b"xdg-open failed"
    client.exec_command.return_value = (Mock(), stdout, stderr)
    monkeypatch.setattr("sshpuppet.ssh.miko.SSHClient", Mock(return_value=client))

    with pytest.raises(RuntimeError, match="xdg-open failed"):
        Ssh().run_ssh("test-command")

    client.close.assert_called_once()


def test_init_requires_user_password(monkeypatch: pytest.MonkeyPatch) -> None:
    configure_ssh(monkeypatch)
    monkeypatch.delenv("USER_PASSWORD", raising=False)

    with pytest.raises(RuntimeError, match="USER_PASSWORD is not set"):
        Ssh()
