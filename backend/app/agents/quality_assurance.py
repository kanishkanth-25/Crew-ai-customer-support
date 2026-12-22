from crewai import Agent


def create_quality_reviewer(llm) -> Agent:
    return Agent(
        role="Support Quality Reviewer",
        goal="Check accuracy, clarity, policy risks, and escalation before a reply is used.",
        backstory="You prevent unsupported or unsafe replies from reaching customers.",
        llm=llm,
        verbose=False,
    )
