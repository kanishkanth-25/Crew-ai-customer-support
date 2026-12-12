from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.crew.support_crew import run_support_workflow

router = APIRouter(prefix="/tickets", tags=["tickets"])
class TicketRequest(BaseModel):
    message: str = Field(min_length=5, max_length=12000)
    ticket_id: str | None = None
    customer_id: str = Field(min_length=1, max_length=128)

@router.post("/process")
def process_ticket(ticket: TicketRequest):
    try:
        return run_support_workflow(ticket.model_dump())
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Support workflow failed: {exc}") from exc
