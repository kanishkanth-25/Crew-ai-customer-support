from crewai import Agent


def create_response_writer(llm) -> Agent:
    return Agent(
        role="Support Response Specialist",
        goal="Draft an empathetic, concise, accurate customer response.",
        backstory="You answer from verified evidence and never promise an unverified outcome.",
        llm=llm,
        verbose=False,
    )
