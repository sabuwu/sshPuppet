import os

import paramiko as miko

from sshpuppet.config import Configs


class Ssh:
    def __init__(self) -> None:
        self.machine_ip = Configs.get_machine_ip()
        self.username = Configs.get_username()
        self.user_password = os.getenv("USER_PASSWORD")
        if not self.user_password:
            raise RuntimeError("USER_PASSWORD is not set")

    def run_ssh(self, command: str) -> str:
        client = miko.SSHClient()
        client.set_missing_host_key_policy(miko.AutoAddPolicy())

        try:
            client.connect(self.machine_ip, username=self.username, password=self.user_password, timeout=5)
            _, stdout, stderr = client.exec_command(command)
            output = stdout.read().decode("utf-8", errors="ignore")
            error = stderr.read().decode("utf-8", errors="ignore")
            exit_status = stdout.channel.recv_exit_status()

            if exit_status != 0:
                raise RuntimeError(error.strip() or f"Remote command exited with status {exit_status}")
            return output
        finally:
            client.close()
