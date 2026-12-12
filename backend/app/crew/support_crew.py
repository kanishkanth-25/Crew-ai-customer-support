import json
from crewai import Agent, Crew, Process, Task
from app.agents.llm_config import get_llm
from app.rag.vector_store import search_knowledge
from app.sentiment.analyzer import analyze_sentiment

def run_support_workflow(ticket: dict) -> dict:
    llm = get_llm()
    text = ticket["message"]
    sentiment = analyze_sentiment(text)
    context = search_knowledge(text)
    context_text = "\n\n".join(f"[{item['source']}] {item['text']}" for item in context) or "No matching internal documentation found. Do not invent policy or product details."
    classifier = Agent(role="Support Ticket Classifier", goal="Classify ticket topic, urgency, sentiment, and whether a human is needed.", backstory="You triage support requests carefully and prioritize risk.", llm=llm, verbose=False)
    knowledge = Agent(role="Knowledge Base Analyst", goal="Select relevant documented facts and identify gaps.", backstory="You use only supplied internal sources and never fabricate policy.", llm=llm, verbose=False)
    writer = Agent(role="Support Response Specialist", goal="Write an empathetic, useful, concise customer reply based on verified context.", backstory="You follow support policy and never promise unverified outcomes.", llm=llm, verbose=False)
    qa = Agent(role="Support Quality Reviewer", goal="Review response for correctness, clarity, policy risks, and escalation needs.", backstory="You prevent unsafe or unsupported replies from reaching customers.", llm=llm, verbose=False)
    t1 = Task(description="Classify this ticket. Return JSON with topic, urgency (low/medium/high/critical), sentiment, summary, human_escalation (boolean), escalation_reason. Treat billing disputes, account security, legal/medical concerns, threats, and suspected data loss as escalation.\nTicket: {ticket}\nSentiment hint: {sentiment}", expected_output="Valid JSON classification", agent=classifier)
    t2 = Task(description="Review ticket and retrieved context. Return a compact evidence summary with source names, relevant facts, and gaps. Never add facts absent from the sources.\nTicket: {ticket}\nRetrieved context:\n{context}", expected_output="Evidence summary with sources and any missing information", agent=knowledge, context=[t1])
    t3 = Task(description="Draft a direct customer-facing response. Acknowledge their issue, answer only from verified context, and ask a focused question if context is insufficient. No internal notes.\nTicket: {ticket}\nEvidence: use the prior task output.", expected_output="Customer reply draft", agent=writer, context=[t1, t2])
    t4 = Task(description="Review the draft against the ticket and evidence. Flag unsupported claims, unsafe guidance, unclear language, or need for human review. Return JSON: {approved: boolean, reply: string, human_escalation: boolean, qa_notes: string}. Rewrite the reply if needed. Escalation is required for high-impact/sensitive cases or missing evidence that blocks safe resolution.\nTicket: {ticket}\nEvidence and draft are in prior task outputs.", expected_output="Valid JSON QA decision and final reply", agent=qa, context=[t1, t2, t3])
    result = Crew(agents=[classifier, knowledge, writer, qa], tasks=[t1, t2, t3, t4], process=Process.sequential, verbose=False).kickoff(inputs={"ticket": json.dumps(ticket), "sentiment": sentiment, "context": context_text})
    raw = str(result)
    try:
        final = json.loads(raw[raw.find("{"):raw.rfind("}")+1])
    except (ValueError, json.JSONDecodeError):
        final = {"approved": False, "reply": "", "human_escalation": True, "qa_notes": "Could not parse QA result; review manually."}
    return {"ticket_id": ticket.get("ticket_id"), "classification": str(t1.output.raw) if t1.output else "", "knowledge_sources": [x["source"] for x in context], **final}
