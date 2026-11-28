from sshpuppet.app.conf.configs import Configs

import paramiko as miko

class App:
    def __init__(self) -> None:
        self.machine_ip = Configs.get_machine_ip()
        self.username = Configs.get_username()
        self.user_password = input(f"[sshPuppet] password for {self.machine_user}: ")

    def run_ssh(self, command: str) -> None:
        client = miko.SSHClient()
        client.set_missing_host_key_policy(miko.AutoAddPolicy())

        try:
            client.connect(self.machine_ip, username=self.username, password=self.user_password, timeout=5)
            stdout, stderr = client.exec_command(command)
            output = stdout.read().decode("utf-8", errors="ignore")
            error = stderr.read().decode("utf-8", errors="ignore")

            return output if output else error
        except Exception as error:
            return f" \x1b[31mConnection error:\x1b[0m {str(error)}"
        finally:
            client.close()

    def Start(self) -> None:
        pass