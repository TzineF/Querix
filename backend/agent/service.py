from backend.agent.graph import graph
from backend.agent.state import AgentState


async def run_agent(
    question: str,
    max_retries: int = 2,
    conversation_history: str = ""
) -> AgentState:

    question = question.strip()

    if not question:

        raise ValueError(
            "Question cannot be empty"
        )

    if not 0 <= max_retries <= 5:

        raise ValueError(
            "Maximum retries must be between 0 and 5"
        )

    initial_state: AgentState = {
        "question": question,
        "retry_count": 0,
        "max_retries": max_retries,
        "retryable": False,
        "status": "pending",
        "error": None,
        "error_stage": None,
        "sql": None,
        "validated_sql": None,
        "execution": None,
        "conversation_history": conversation_history
    }

    result = await graph.ainvoke(
        initial_state,
        config={
            "recursion_limit": 30
        }
    )

    return result