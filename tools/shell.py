import subprocess
from typing import Dict, Any

from tools.filesystem import BASE_DIR
from tools.safety import is_command_blocked


def run_shell(command: str) -> Dict[str, Any]:
    """
    Run a shell command in the project root (BASE_DIR) and capture output.

    - If the command matches obviously dangerous patterns, we don't run it.
      We return an error object instead.
    - Later, the agent layer will still ask the user for confirmation.
    """
    if is_command_blocked(command):
        return {
            "command": command,
            "returncode": None,
            "stdout": "",
            "stderr": "",
            "error": "Blocked by safety rules (dangerous command).",
        }

    result = subprocess.run(
        command,
        cwd=BASE_DIR,
        shell=True,
        text=True,
        capture_output=True,
    )

    return {
        "command": command,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
