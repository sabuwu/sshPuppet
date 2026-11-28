from sshpuppet.app.conf.configs import Configs

class App:
    def __init__(self) -> None:
        self.machine_ip = Configs.get_machine_ip()
        self.machine_user = Configs.get_machine_user()
        self.password = input(f"[sshPuppet] password for {self.machine_user}: ")

    def Start(self) -> None:
        pass