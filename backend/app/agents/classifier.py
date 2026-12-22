from crewai import Agent


def create_classifier(llm) -> Agent:
    return Agent(
        role="Support Ticket Classifier",
        goal="Classify the issue, urgency, sentiment, and need for human escalation.",
        backstory="You triage customer requests carefully and prioritize customer safety.",
        llm=llm,
        verbose=False,
    )
