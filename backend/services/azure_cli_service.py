import subprocess
import json


def verify_azure_subscription(subscription_id: str, timeout: int = 30):
    try:
        result = subprocess.run(
            [
                "az", "account", "show", "--subscription", subscription_id,
                "--output", "json", "--only-show-errors"
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("Azure CLI account preflight failed") from error

    if result.returncode != 0:
        raise RuntimeError("Azure CLI could not access the configured subscription")

    try:
        account = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError("Azure CLI returned an invalid account response") from error

    if str(account.get("id", "")).casefold() != subscription_id.casefold():
        raise RuntimeError("Azure CLI returned a different subscription")
    if str(account.get("state", "Enabled")).casefold() != "enabled":
        raise RuntimeError("The configured Azure subscription is not enabled")

    return True


def execute_azure_command(
    command: list[str],
    timeout: int = 120
):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False
        )
    except subprocess.TimeoutExpired as error:
        return {
            "command": command,
            "stdout": error.stdout or "",
            "stderr": error.stderr or "Azure CLI command timed out",
            "return_code": None,
            "success": False
        }

    return {
        "command": command,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "return_code": result.returncode,
        "success": result.returncode == 0
    }