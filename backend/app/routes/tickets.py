from typing import Literal

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, status
from fastapi import Depends
from pydantic import BaseModel, Field
from app.dependencies import get_current_user, require_roles
from app.crew.support_crew import run_support_workflow
from app.database import (
    create_ticket, get_ticket, list_tickets, mark_ticket_processing,
    review_ticket, save_ticket_result,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


def _visible_ticket(ticket: dict, user: dict) -> dict:
    """Hide internal workflow data from customer accounts."""
    if user["role"] != "customer":
        return ticket
    visible = dict(ticket)
    if ticket.get("result") is not None:
        result = ticket["result"]
        visible["result"] = {
            "reply": result.get("reply", ""),
            "approved": result.get("approved", False),
        }
    return visible


class TicketCreate(BaseModel):
    message: str = Field(min_length=5, max_length=12000)
    customer_id: str | None = Field(default=None, min_length=1, max_length=128)


class TicketRequest(TicketCreate):
    ticket_id: str | None = None


class ReviewRequest(BaseModel):
    action: Literal["approve", "edit", "reject"]
    edited_reply: str | None = Field(default=None, max_length=12000)
    comment: str = Field(default="", max_length=4000)


def _run_ticket_workflow(ticket_id: str) -> None:
    """Run automatically after ticket creation without exposing a staff endpoint."""
    ticket = get_ticket(ticket_id)
    if ticket is None:
        return
    try:
        save_ticket_result(ticket_id, run_support_workflow(ticket))
    except Exception as exc:
        save_ticket_result(ticket_id, {
            "ticket_id": ticket_id,
            "customer_id": ticket["customer_id"],
            "approved": False,
            "reply": "",
            "human_escalation": True,
            "qa_notes": f"Automatic workflow failed: {exc}",
            "workflow_trace": [{"stage": "workflow", "status": "failed"}],
        })


@router.post("", status_code=status.HTTP_201_CREATED)
def create_local_ticket(
    ticket: TicketCreate,
    background_tasks: BackgroundTasks,
    user: dict = Depends(get_current_user),
):
    """Create a ticket in PostgreSQL with a generated ID."""
    customer_id = user["user_id"] if user["role"] == "customer" else ticket.customer_id
    if not customer_id:
        raise HTTPException(status_code=422, detail="customer_id is required for staff-created tickets")
    created = create_ticket(customer_id, ticket.message)
    mark_ticket_processing(created["ticket_id"])
    background_tasks.add_task(_run_ticket_workflow, created["ticket_id"])
    created["status"] = "processing"
    return created


@router.get("")
def get_local_tickets(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    status: Literal["new", "draft_ready", "needs_human", "approved", "rejected"] | None = None,
    user: dict = Depends(get_current_user),
):
    """List tickets in pages, optionally filtered by their current status."""
    owner_id = user["user_id"] if user["role"] == "customer" else None
    return [
        _visible_ticket(ticket, user)
        for ticket in list_tickets(limit=limit, offset=offset, status=status, customer_id=owner_id)
    ]


@router.get("/{ticket_id}")
def get_local_ticket(ticket_id: str, user: dict = Depends(get_current_user)):
    ticket = get_ticket(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if user["role"] == "customer" and ticket["customer_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="You can only access your own tickets")
    return _visible_ticket(ticket, user)


@router.get("/{ticket_id}/trace")
def get_ticket_trace(
    ticket_id: str, user: dict = Depends(require_roles("admin"))
):
    """Return internal workflow stage trace for administrators."""
    ticket = get_ticket(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    result = ticket.get("result") or {}
    return {
        "ticket_id": ticket_id,
        "status": ticket["status"],
        "workflow_trace": result.get("workflow_trace", []),
        "classification": result.get("classification", {}),
        "knowledge_sources": result.get("knowledge_sources", []),
        "qa_notes": result.get("qa_notes", ""),
    }


@router.post("/{ticket_id}/review")
def review_local_ticket(
    ticket_id: str,
    review: ReviewRequest,
    user: dict = Depends(require_roles("agent", "admin")),
):
    """Approve, edit, or reject a generated draft and record the reviewer."""
    try:
        updated = review_ticket(
            ticket_id=ticket_id,
            reviewer_id=user["user_id"],
            action=review.action,
            edited_reply=review.edited_reply,
            comment=review.comment,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if updated is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return updated


@router.post("/{ticket_id}/process")
def process_local_ticket(
    ticket_id: str, user: dict = Depends(require_roles("agent", "admin"))
):
    ticket = get_ticket(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    try:
        result = run_support_workflow(ticket)
        save_ticket_result(ticket_id, result)
        return result
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Support workflow failed: {exc}") from exc

@router.post("/process")
def process_ticket(
    ticket: TicketRequest, user: dict = Depends(require_roles("agent", "admin"))
):
    try:
        return run_support_workflow(ticket.model_dump())
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Support workflow failed: {exc}") from exc


