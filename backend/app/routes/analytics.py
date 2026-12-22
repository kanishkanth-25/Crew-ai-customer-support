from fastapi import APIRouter, Depends

from app.database import list_tickets
from app.dependencies import require_roles

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def analytics_summary(user: dict = Depends(require_roles("admin"))):
    """Return a status summary for the admin dashboard."""
    tickets = list_tickets(limit=200, offset=0)
    counts: dict[str, int] = {}
    for ticket in tickets:
        counts[ticket["status"]] = counts.get(ticket["status"], 0) + 1
    return {"ticket_count": len(tickets), "by_status": counts}
