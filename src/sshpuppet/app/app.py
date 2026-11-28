from sshpuppet.app.conf.configs import Configs

from dotenv import load_dotenv

load_dotenv()


class App:
    def __init__(self) -> None:
        self.machine_ip = Configs.get_machine_ip()

    def Start(self) -> None:
        pass