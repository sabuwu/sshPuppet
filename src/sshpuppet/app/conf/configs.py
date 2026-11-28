import socket
import sys


class Configs:
    @staticmethod
    def get_machine_ip() -> str:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        try:
            sock.connect(("8.8.8.8", 80))
            print(f" \x1b[33mIP:\x1b[0m {sock.getsockname()[0]}")
            return sock.getsockname()[0]
        except OSError:
            sys.exit("\x1b[33mError:\x1b[0m Unable to obtain the machine's IP.")
        finally:
            sock.close()
