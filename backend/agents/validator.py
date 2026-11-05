from pydantic import ValidationError

from models.action_model import AzureAction
from models.action_model import AzurePlan


def validate_action(
    action: dict
):
    try:
        AzureAction.model_validate(action)
    except ValidationError as error:
        return {
            "valid": False,
            "errors": error.errors(include_url=False)
        }

    return {"valid": True}


def validate_plan(plan: dict):
    try:
        AzurePlan.model_validate(plan)
    except ValidationError as error:
        return {
            "valid": False,
            "errors": error.errors(include_url=False)
        }

    return {"valid": True}