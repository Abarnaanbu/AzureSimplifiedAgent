import json

from config import settings
from services.command_builder import (
    build_command,
    build_plan_commands
)

from services.azure_cli_service import (
    execute_azure_command,
    verify_azure_subscription
)

from services.audit_service import (
    log_execution
)
from agents.recovery import analyze_execution_failure


def execute_action(action: dict, approval_id: str):

    command = build_command(action)
    if not settings.AZURE_SUBSCRIPTION_ID:
        raise RuntimeError("Set AZURE_SUBSCRIPTION_ID before enabling Azure execution")

    verify_azure_subscription(settings.AZURE_SUBSCRIPTION_ID)
    command.extend(["--subscription", settings.AZURE_SUBSCRIPTION_ID])

    result = execute_azure_command(
        command
    )

    status = (
        "SUCCESS"
        if result["success"]
        else "FAILED"
    )

    log_execution(
        command=json.dumps({
            "approval_id": approval_id,
            "action": action,
            "command": command,
            "subscription_id": settings.AZURE_SUBSCRIPTION_ID
        }),
        status=status,
        stdout=result["stdout"],
        stderr=result["stderr"]
    )

    return result


def execute_plan(plan: dict, approval_id: str) -> dict:
    results = []
    for index, action in enumerate(plan["actions"], start=1):
        result = execute_action(action, approval_id=approval_id)
        results.append({"step": index, "action": action, **result})
        if not result["success"]:
            break

    succeeded = len(results) == len(plan["actions"]) and all(
        result["success"] for result in results
    )
    execution = {"success": succeeded, "results": results}
    if not succeeded:
        recovery = analyze_execution_failure(
            plan.get("request", ""), plan, results
        )
        if recovery["suggested_actions"]:
            recovery["command_previews"] = build_plan_commands({
                "request": plan.get("request", ""),
                "actions": recovery["suggested_actions"],
            })
        execution["recovery"] = recovery
    return execution