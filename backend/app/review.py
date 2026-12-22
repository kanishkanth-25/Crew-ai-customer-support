"""Human review transitions for generated support replies."""

from datetime import datetime, timezone


REVIEWABLE_STATUSES = {"draft_ready", "needs_human"}
REVIEW_ACTIONS = {"approve", "edit", "reject"}


def apply_review(
    result: dict,
    *,
    current_status: str,
    reviewer_id: str,
    action: str,
    edited_reply: str | None = None,
    comment: str = "",
) -> tuple[dict, str]:
    """Apply one review action and return the new result and ticket status."""
    if current_status not in REVIEWABLE_STATUSES:
        raise ValueError("Only draft_ready or needs_human tickets can be reviewed")
    if action not in REVIEW_ACTIONS:
        raise ValueError("action must be approve, edit, or reject")
    if not reviewer_id.strip():
        raise ValueError("reviewer_id is required")
    if action == "edit" and not edited_reply:
        raise ValueError("edited_reply is required when action is edit")
    if action == "reject" and not comment.strip():
        raise ValueError("comment is required when action is reject")

    updated = dict(result)
    previous_reply = str(updated.get("reply") or "")
    if action == "edit":
        updated["reply"] = edited_reply.strip()
        draft = dict(updated.get("draft") or {})
        draft["reply"] = updated["reply"]
        updated["draft"] = draft
        new_status = "draft_ready"
        updated["approved"] = False
    elif action == "approve":
        new_status = "approved"
        updated["approved"] = True
        updated["human_escalation"] = False
    else:
        new_status = "rejected"
        updated["approved"] = False
        updated["human_escalation"] = True

    reviewed_at = datetime.now(timezone.utc).isoformat()
    entry = {
        "reviewer_id": reviewer_id.strip(),
        "action": action,
        "comment": comment.strip(),
        "previous_reply": previous_reply,
        "edited_reply": updated.get("reply", "") if action == "edit" else None,
        "reviewed_at": reviewed_at,
    }
    history = list(updated.get("review_history") or [])
    history.append(entry)
    updated["review_history"] = history
    updated["last_review"] = entry
    return updated, new_status
