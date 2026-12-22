"""Four-agent, sequential customer-support workflow."""

import json
from datetime import datetime, timezone
from typing import Literal

from crewai import Crew, Process, Task
from pydantic import BaseModel, Field, ValidationError

from app.agents.llm_config import get_llm
from app.agents.classifier import create_classifier
from app.agents.knowledge_agent import create_knowledge_analyst
from app.agents.solution_generator import create_response_writer
from app.agents.quality_assurance import create_quality_reviewer
from app.config import CREWAI_TRACING_ENABLED
from app.rag.retriever import format_context, retrieve_knowledge
from app.sentiment.analyzer import analyze_sentiment


class ClassificationOutput(BaseModel):
    topic: str
    urgency: Literal["low", "medium", "high", "critical"]
    sentiment: Literal["positive", "neutral", "negative"]
    summary: str
    human_escalation: bool
    escalation_reason: str = ""


class KnowledgeOutput(BaseModel):
    evidence_summary: str
    sources: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)


class DraftOutput(BaseModel):
    reply: str


class QAOutput(BaseModel):
    approved: bool
    reply: str
    human_escalation: bool
    qa_notes: str = ""


def _task_model(task: Task, model: type[BaseModel]) -> BaseModel:
    """Read a typed task result and fail closed if CrewAI returned malformed data."""
    output = task.output
    if output is None:
        raise ValueError(f"{model.__name__} task returned no output")
    typed = getattr(output, "pydantic", None)
    if isinstance(typed, model):
        return typed
    raw = getattr(output, "raw", str(output))
    try:
        if isinstance(raw, dict):
            return model.model_validate(raw)
        text = str(raw).strip()
        start, end = text.find("{"), text.rfind("}") + 1
        if start < 0 or end <= start:
            raise ValueError("no JSON object")
        return model.model_validate_json(text[start:end])
    except (ValueError, ValidationError) as exc:
        raise ValueError(f"{model.__name__} output was invalid") from exc


def run_support_workflow(ticket: dict) -> dict:
    """Classify, retrieve evidence, draft, and quality-check a ticket reply."""
    llm = get_llm()
    ticket_text = ticket["message"]
    sentiment = analyze_sentiment(ticket_text)

    # Chroma searches the local support articles supplied with this project.
    retrieved_docs = retrieve_knowledge(ticket_text)
    context_text = format_context(retrieved_docs)

    classifier = create_classifier(llm)
    knowledge_analyst = create_knowledge_analyst(llm)
    response_writer = create_response_writer(llm)
    quality_reviewer = create_quality_reviewer(llm)

    classify_task = Task(
        description=(
            "Classify the ticket. Return JSON with topic, urgency (low/medium/high/critical), "
            "sentiment, summary, human_escalation (boolean), and escalation_reason. Escalate "
            "billing disputes, account security, legal/medical concerns, threats, or suspected "
            "data loss.\nTicket: {ticket}\nSentiment hint: {sentiment}"
        ),
        expected_output="JSON classification with urgency and escalation decision",
        agent=classifier,
        output_pydantic=ClassificationOutput,
    )
    knowledge_task = Task(
        description=(
            "Summarize evidence relevant to the issue and name its source. Internal retrieved "
            "documents are authoritative. Use only the supplied local documents; do not "
            "search the public web or invent policy. State what information is missing.\n"
            "Ticket: {ticket}\nLocal knowledge articles:\n{context}"
        ),
        expected_output="Evidence summary with source names and any unresolved gaps",
        agent=knowledge_analyst,
        context=[classify_task],
        output_pydantic=KnowledgeOutput,
    )
    draft_task = Task(
        description=(
            "Write a concise, empathetic customer-facing reply based on the ticket and verified "
            "evidence. Do not include internal notes, speculate, or promise an outcome. If facts "
            "are missing, ask one focused question or say a human will follow up.\n"
            "Ticket: {ticket}\nUse the evidence from the prior task."
        ),
        expected_output="Customer-facing reply draft",
        agent=response_writer,
        context=[classify_task, knowledge_task],
        output_pydantic=DraftOutput,
    )
    qa_task = Task(
        description=(
            "Review the draft for accuracy, clarity, unsupported statements, and policy risks. "
            "Return JSON with approved (boolean), reply, human_escalation (boolean), and "
            "qa_notes. Escalate sensitive or high-impact cases, or cases where missing evidence "
            "prevents a safe answer. Rewrite the reply if needed.\n"
            "Ticket: {ticket}\nUse the evidence and draft from prior tasks."
        ),
        expected_output="JSON QA decision and final customer reply",
        agent=quality_reviewer,
        context=[classify_task, knowledge_task, draft_task],
        output_pydantic=QAOutput,
    )

    crew = Crew(
        agents=[classifier, knowledge_analyst, response_writer, quality_reviewer],
        tasks=[classify_task, knowledge_task, draft_task, qa_task],
        process=Process.sequential,
        verbose=False,
        tracing=CREWAI_TRACING_ENABLED,
    )
    started_at = datetime.now(timezone.utc).isoformat()
    crew.kickoff(
        inputs={
            "ticket": json.dumps(ticket),
            "sentiment": sentiment,
            "context": context_text,
        }
    )
    finished_at = datetime.now(timezone.utc).isoformat()
    trace = [
        {"stage": "sentiment_analysis", "status": "completed", "started_at": started_at},
        {"stage": "ticket_classifier", "status": "completed" if classify_task.output else "failed"},
        {"stage": "knowledge_analyst", "status": "completed" if knowledge_task.output else "failed"},
        {"stage": "response_writer", "status": "completed" if draft_task.output else "failed"},
        {"stage": "quality_assurance", "status": "completed" if qa_task.output else "failed"},
        {"stage": "workflow", "status": "completed", "finished_at": finished_at},
    ]

    # Every stage is validated independently. A malformed QA response fails closed.
    try:
        classification = _task_model(classify_task, ClassificationOutput)
        knowledge = _task_model(knowledge_task, KnowledgeOutput)
        draft = _task_model(draft_task, DraftOutput)
        qa = _task_model(qa_task, QAOutput)
    except ValueError as exc:
        return {
            "ticket_id": ticket.get("ticket_id"),
            "customer_id": ticket.get("customer_id"),
            "sentiment_hint": sentiment,
            "classification": {},
            "knowledge_summary": {},
            "draft": {"reply": ""},
            "knowledge_sources": [doc["source"] for doc in retrieved_docs],
            "workflow_trace": trace,
            "approved": False,
            "reply": "",
            "human_escalation": True,
            "qa_notes": f"Workflow output validation failed: {exc}",
        }

    return {
        "ticket_id": ticket.get("ticket_id"),
        "customer_id": ticket.get("customer_id"),
        "sentiment_hint": sentiment,
        "classification": classification.model_dump(),
        "knowledge_summary": knowledge.model_dump(),
        "draft": draft.model_dump(),
        "knowledge_sources": [doc["source"] for doc in retrieved_docs],
        "workflow_trace": trace,
        **qa.model_dump(),
    }
