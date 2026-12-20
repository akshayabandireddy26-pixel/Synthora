from app.agents.base import run_agent

def analyze(question, research):
    return run_agent(
        "Evidence Analyst",
        "Extract the main claims from the research. Classify each as "
        "supported by supplied information, an inference, or requiring "
        "external evidence. Identify evidence gaps.",
        f"Question: {question}\nResearcher findings:\n{research}",
    )
