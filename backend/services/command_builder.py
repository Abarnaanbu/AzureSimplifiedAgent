from models.action_model import AzureAction
from models.action_model import AzurePlan


def build_command(action: dict | AzureAction) -> list[str]:
    validated = AzureAction.model_validate(action)
    resource_name = validated.resource_name
    resource_group = validated.resource_group
    location = validated.location
    output_args = ["--output", "json", "--only-show-errors"]

    if validated.service == "resource_group":
        command = ["az", "group", "create", "--name", resource_group, "--location", location]
    elif validated.service == "storage":
        command = [
            "az", "storage", "account", "create", "--name", resource_name,
            "--resource-group", resource_group, "--location", location,
            "--sku", "Standard_LRS"
        ]
    elif validated.service == "vm":
        command = [
            "az", "vm", "create", "--name", resource_name,
            "--resource-group", resource_group, "--image", "Ubuntu2204",
            "--size", "Standard_B2s", "--location", location,
            "--admin-username", "azureuser", "--generate-ssh-keys"
        ]
    else:
        command = [
            "az", "functionapp", "create", "--name", resource_name,
            "--resource-group", resource_group, "--storage-account",
            validated.parameters["storage_account"],
            "--consumption-plan-location", location, "--runtime", "python"
        ]

    return command + output_args


def build_plan_commands(plan: dict | AzurePlan) -> list[list[str]]:
    validated = AzurePlan.model_validate(plan)
    return [build_command(action) for action in validated.actions]