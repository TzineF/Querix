from typing import Literal

from backend.agent.state import AgentState


def route_after_generation(
    state: AgentState
) -> Literal["validate", "end"]:

    if state.get("status") == "generated":

        return "validate"

    return "end"


def route_after_validation(
    state: AgentState
) -> Literal["execute", "end"]:

    if state.get("status") == "validated":

        return "execute"

    return "end"


def route_after_execution(
    state: AgentState
) -> Literal["correct", "end"]:

    if state.get("status") == "completed":

        return "end"

    retryable = state.get("retryable", False)

    retry_count = state.get("retry_count", 0)

    max_retries = state.get("max_retries", 2)

    if retryable and retry_count < max_retries:

        return "correct"

    return "end"


def route_after_correction(
    state: AgentState
) -> Literal["validate", "end"]:

    if state.get("status") == "generated":

        return "validate"

    return "end"