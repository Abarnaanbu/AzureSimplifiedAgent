import hmac
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from config import settings
from agents.planner import (
    create_execution_plan
)

from agents.validator import (
    validate_plan
)

from agents.executor import (
    execute_plan
)
from services.approval_service import (
    approve_action,
    claim_approved_action,
    create_approval,
    finish_approval,
    get_approval,
)
from services.command_builder import build_plan_commands
from models.action_model import AzurePlan

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


class ChatRequest(BaseModel):

    message: str


class ExecuteRequest(BaseModel):

    approval_id: UUID


class ApprovalCreateRequest(BaseModel):

    plan: AzurePlan


def _require_approval_token(authorization: str | None) -> None:
    expected_token = settings.AZURE_AGENT_EXECUTION_APPROVAL_TOKEN
    if not settings.AZURE_AGENT_EXECUTION_ENABLED or not expected_token:
        raise HTTPException(status_code=403, detail="Azure execution is disabled")
    expected_header = f"Bearer {expected_token}"
    if not authorization or not hmac.compare_digest(authorization, expected_header):
        raise HTTPException(status_code=403, detail="Execution approval is required")


@router.post("")
def chat(
    request: ChatRequest
):

    plan = create_execution_plan(
        request.message
    )

    validation = validate_plan(plan)
    if not validation["valid"]:
        return {"validation": validation}

    return {
        **plan,
        "validation": validation,
        "command_previews": build_plan_commands(plan),
        "subscription_id": settings.AZURE_SUBSCRIPTION_ID
    }


@router.post("/execute")
def execute(
    request: ExecuteRequest,
    authorization: str | None = Header(default=None)
):
    expected_token = settings.AZURE_AGENT_EXECUTION_APPROVAL_TOKEN
    if not settings.AZURE_AGENT_EXECUTION_ENABLED or not expected_token:
        raise HTTPException(status_code=403, detail="Azure execution is disabled")
    if not settings.AZURE_SUBSCRIPTION_ID:
        raise HTTPException(status_code=503, detail="Azure subscription is not configured")

    expected_header = f"Bearer {expected_token}"
    if not authorization or not hmac.compare_digest(authorization, expected_header):
        raise HTTPException(status_code=403, detail="Execution approval is required")

    try:
        plan = claim_approved_action(request.approval_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    try:
        result = execute_plan(plan, approval_id=str(request.approval_id))
    except Exception as error:
        finish_approval(request.approval_id, False)
        raise HTTPException(status_code=502, detail="Azure execution failed") from error

    try:
        finish_approval(request.approval_id, result["success"])
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Azure execution completed but approval status was not recorded"
        ) from error

    return {"plan": plan, "execution": result}


@router.post("/approvals")
def request_approval(
    request: ApprovalCreateRequest,
    authorization: str | None = Header(default=None)
):
    _require_approval_token(authorization)
    if not settings.AZURE_SUBSCRIPTION_ID:
        raise HTTPException(status_code=503, detail="Azure subscription is not configured")
    try:
        return create_approval(request.plan.model_dump())
    except Exception as error:
        raise HTTPException(status_code=503, detail="Could not create approval") from error


@router.get("/approvals/{approval_id}")
def read_approval(
    approval_id: UUID,
    authorization: str | None = Header(default=None)
):
    _require_approval_token(authorization)
    try:
        approval = get_approval(approval_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {
        **approval,
        "command_previews": build_plan_commands(approval["plan"]),
        "subscription_id": settings.AZURE_SUBSCRIPTION_ID,
    }


@router.post("/approvals/{approval_id}/approve")
def approve(
    approval_id: UUID,
    authorization: str | None = Header(default=None)
):
    _require_approval_token(authorization)
    try:
        return approve_action(approval_id, settings.AZURE_AGENT_APPROVER_NAME)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error