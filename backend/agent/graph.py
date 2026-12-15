from langgraph.graph import StateGraph, START, END

from backend.agent.state import AgentState

from backend.agent.nodes import (
    generate_node,
    validate_node,
    execute_node,
    correct_node
)

from backend.agent.routing import (
    route_after_generation,
    route_after_validation,
    route_after_execution,
    route_after_correction
)


def build_graph():

    builder = StateGraph(AgentState)

    # Register nodes

    builder.add_node("generate", generate_node)

    builder.add_node("validate", validate_node)

    builder.add_node("execute", execute_node)

    builder.add_node("correct", correct_node)

    # Entry point

    builder.add_edge(START, "generate")

    # Conditional edges

    builder.add_conditional_edges(
        "generate",
        route_after_generation,
        {
            "validate": "validate",
            "end": END
        }
    )

    builder.add_conditional_edges(
        "validate",
        route_after_validation,
        {
            "execute": "execute",
            "end": END
        }
    )

    builder.add_conditional_edges(
        "execute",
        route_after_execution,
        {
            "correct": "correct",
            "end": END
        }
    )

    builder.add_conditional_edges(
        "correct",
        route_after_correction,
        {
            "validate": "validate",
            "end": END
        }
    )

    return builder.compile()


graph = build_graph()