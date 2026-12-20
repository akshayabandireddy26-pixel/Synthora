from app.agents.base import run_agent

def challenge(question, research, evidence):
    return run_agent(
        "Skeptic",
        "Challenge the reasoning. Identify assumptions, alternative "
        "explanations, possible biases, weaknesses and contradictions. "
        "Do not invent counter-evidence.",
        f"Question: {question}\nResearch:\n{research}\nEvidence analysis:\n{evidence}",
    )
