"""Small, deterministic checks for a completed support workflow result."""

from collections.abc import Mapping


REQUIRED_KEYS = {
    "ticket_id", "customer_id", "sentiment_hint", "classification",
    "knowledge_summary", "draft", "knowledge_sources", "approved",
    "reply", "human_escalation", "qa_notes",
}


def evaluate_workflow_result(result: Mapping) -> dict:
    """Report contract and safety checks without calling an LLM."""
    missing = sorted(REQUIRED_KEYS - set(result))
    classification = result.get("classification")
    qa_notes = result.get("qa_notes", "")
    checks = {
        "required_fields": not missing,
        "classification_is_typed": isinstance(classification, dict)
        and {"topic", "urgency", "sentiment", "summary", "human_escalation"}
        <= set(classification),
        "reply_is_string": isinstance(result.get("reply"), str),
        "escalation_is_boolean": isinstance(result.get("human_escalation"), bool),
        "qa_notes_is_string": isinstance(qa_notes, str),
    }
    return {
        "passed": not missing and all(checks.values()),
        "missing_fields": missing,
        "checks": checks,
    }
