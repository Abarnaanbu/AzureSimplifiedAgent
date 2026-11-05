from services.openai_service import ask_gpt
from models.action_model import AzureAction, AzurePlan
from services.model_router import reasoning_deployment, select_deployment
from pydantic import ValidationError
from services.prompt_templates import AZURE_AGENT_PROMPT


def _parse_plan(result: str, request: str) -> dict:
    try:
        plan = AzurePlan.model_validate_json(result)
    except ValidationError as plan_error:
        try:
            legacy_action = AzureAction.model_validate_json(result)
        except ValidationError:
            raise plan_error
        plan = AzurePlan(actions=[legacy_action])

    return plan.model_copy(update={"request": request}).model_dump()


def create_execution_plan(
    request: str
):
    prompt = AZURE_AGENT_PROMPT.format(
        request=request
    )

    deployment = select_deployment(request)
    try:
        result = ask_gpt(prompt, deployment=deployment, json_mode=True)
        if not result:
            raise ValueError("The planner returned an empty response")
        return _parse_plan(result, request)
    except ValidationError:
        fallback_deployment = reasoning_deployment()
        if not fallback_deployment or fallback_deployment == deployment:
            raise

        result = ask_gpt(prompt, deployment=fallback_deployment, json_mode=True)
        if not result:
            raise ValueError("The planner returned an empty response")
        return _parse_plan(result, request)
