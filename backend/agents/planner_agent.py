
def create_execution_plan(question):
    """
    Planner Agent:
    Determines which agents are required
    to answer an ESG question.
    """

    if not question or not question.strip():
        raise ValueError("Please enter an ESG question.")

    question_lower = question.lower()

    agents = [
        "Document Extraction",
        "ESG Mapping",
        "RAG"
    ]

    if any(word in question_lower for word in [
        "percentage",
        "reduction",
        "increase",
        "total",
        "calculate",
        "emission",
        "energy consumption",
        "water consumption",
        "amount",
        "value"
    ]):
        agents.extend([
            "Calculation",
            "Verification"
        ])

    if any(word in question_lower for word in [
        "compliance",
        "regulation",
        "standard",
        "violation",
        "risk",
        "requirement"
    ]):
        agents.append("Compliance")

    if any(word in question_lower for word in [
        "latest",
        "current",
        "external",
        "industry",
        "benchmark"
    ]):
        agents.extend([
            "Research",
            "Web Search"
        ])

    return {
        "status": "success",
        "question": question,
        "execution_plan": agents,
        "total_agents": len(agents)
    }
