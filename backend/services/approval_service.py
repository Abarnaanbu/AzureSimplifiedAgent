from datetime import datetime, timedelta
from uuid import UUID

from config import settings
from db.connection import SessionLocal
from db.models import ActionApproval


def _serialize(approval: ActionApproval) -> dict:
    return {
        "approval_id": str(approval.id),
        "plan": approval.action,
        "status": approval.status,
        "approved_by": approval.approved_by,
        "created_at": approval.created_at.isoformat(),
        "expires_at": approval.expires_at.isoformat(),
        "approved_at": (
            approval.approved_at.isoformat() if approval.approved_at else None
        ),
    }


def create_approval(action: dict) -> dict:
    if settings.AZURE_AGENT_APPROVAL_TTL_SECONDS < 60:
        raise ValueError("Approval expiry must be at least 60 seconds")

    now = datetime.utcnow()
    db = SessionLocal()
    try:
        approval = ActionApproval(
            action=action,
            status="PENDING",
            created_at=now,
            expires_at=now + timedelta(
                seconds=settings.AZURE_AGENT_APPROVAL_TTL_SECONDS
            ),
        )
        db.add(approval)
        db.commit()
        db.refresh(approval)
        return _serialize(approval)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_approval(approval_id: UUID) -> dict:
    db = SessionLocal()
    try:
        approval = db.query(ActionApproval).filter(
            ActionApproval.id == approval_id
        ).first()
        if approval is None:
            raise LookupError("Approval was not found")
        return _serialize(approval)
    finally:
        db.close()


def approve_action(approval_id: UUID, approved_by: str) -> dict:
    db = SessionLocal()
    try:
        approval = db.query(ActionApproval).filter(
            ActionApproval.id == approval_id
        ).with_for_update().first()
        if approval is None:
            raise LookupError("Approval was not found")
        if approval.status != "PENDING":
            raise ValueError("Approval is no longer pending")
        if approval.expires_at <= datetime.utcnow():
            approval.status = "EXPIRED"
            db.commit()
            raise ValueError("Approval has expired")

        approval.status = "APPROVED"
        approval.approved_by = approved_by
        approval.approved_at = datetime.utcnow()
        db.commit()
        db.refresh(approval)
        return _serialize(approval)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def claim_approved_action(approval_id: UUID) -> dict:
    db = SessionLocal()
    try:
        approval = db.query(ActionApproval).filter(
            ActionApproval.id == approval_id
        ).with_for_update().first()
        if approval is None:
            raise LookupError("Approval was not found")
        if approval.status != "APPROVED":
            raise ValueError("Action has not been approved or was already used")
        if approval.expires_at <= datetime.utcnow():
            approval.status = "EXPIRED"
            db.commit()
            raise ValueError("Approval has expired")

        approval.status = "EXECUTING"
        action = dict(approval.action)
        db.commit()
        return action
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def finish_approval(approval_id: UUID, succeeded: bool) -> None:
    db = SessionLocal()
    try:
        approval = db.query(ActionApproval).filter(
            ActionApproval.id == approval_id
        ).with_for_update().first()
        if approval is None or approval.status != "EXECUTING":
            raise LookupError("Executing approval was not found")
        approval.status = "SUCCEEDED" if succeeded else "FAILED"
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()