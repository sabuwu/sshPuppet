from sshpuppet.app.conf.configs import Configs

from dotenv import load_dotenv

import os, sys

load_dotenv()

class App:
    def __init__(self) -> None:
        MACHINE_IP = Configs.get_machine_ip()