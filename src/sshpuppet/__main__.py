import os

import uvicorn
from dotenv import load_dotenv


def main() -> None:
    load_dotenv()
    uvicorn.run(
        "sshpuppet.app:app",
        host=os.getenv("SSH_PUPPET_HOST", "0.0.0.0"),
        port=int(os.getenv("SSH_PUPPET_PORT", "8000")),
    )


if __name__ == "__main__":
    main()
