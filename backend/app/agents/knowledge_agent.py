from crewai import Agent


def create_knowledge_analyst(llm) -> Agent:
    return Agent(
        role="Knowledge Base Analyst",
        goal="Find relevant verified facts and clearly identify evidence gaps.",
        backstory=(
            "You use internal documents as the authority for company policy. "
            "Use only the supplied local documents and ticket context. Never invent policy. "
            "State clearly when the local knowledge base does not contain an answer."
        ),
        llm=llm,
        verbose=False,
    )
