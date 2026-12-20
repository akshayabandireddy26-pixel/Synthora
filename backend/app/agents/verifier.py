from app.agents.base import run_agent

def verify(question, research, evidence, criticism):
    return run_agent(
        "Verifier",
        "Audit the claims and reasoning. Identify which claims are "
        "internally consistent, which remain unverified, and which "
        "should be qualified or excluded. Do not claim external fact-checking.",
        f"Question: {question}\nResearch:\n{research}\n"
        f"Evidence analysis:\n{evidence}\nSkeptic review:\n{criticism}",
    )
