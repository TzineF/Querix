import pytest

from backend.agent.graph import graph

from backend.agent.service import run_agent

from unittest.mock import patch, AsyncMock

from backend.agent.graph import build_graph


def test_graph_nodes():

    nodes = graph.get_graph().nodes

    expected = {
        "generate",
        "validate",
        "execute",
        "correct"
    }

    assert expected.issubset(nodes)


@pytest.mark.asyncio
async def test_empty_question():

    with pytest.raises(ValueError):

        await run_agent("")


@pytest.mark.asyncio
async def test_invalid_retry_limit():

    with pytest.raises(ValueError):

        await run_agent(
            "Count customers",
            max_retries=-1
        )


@pytest.mark.asyncio
async def test_successful_workflow():

    with (
        patch(
            "backend.agent.graph.generate_node",
            new_callable=AsyncMock
        ) as generate,

        patch(
            "backend.agent.graph.validate_node",
            new_callable=AsyncMock
        ) as validate,

        patch(
            "backend.agent.graph.execute_node",
            new_callable=AsyncMock
        ) as execute,

        patch(
            "backend.agent.graph.correct_node",
            new_callable=AsyncMock
        ) as correct
    ):

        generate.return_value = {
            "sql": "SELECT COUNT(*) FROM customers",
            "status": "generated"
        }

        validate.return_value = {
            "validated_sql": "SELECT COUNT(*) FROM public.customers LIMIT 500",
            "status": "validated"
        }

        execute.return_value = {
            "status": "completed",
            "retryable": False
        }

        test_graph = build_graph()

        result = await test_graph.ainvoke({
            "question": "Count customers",
            "retry_count": 0,
            "max_retries": 2
        })

        assert result["status"] == "completed"

        generate.assert_awaited_once()

        validate.assert_awaited_once()

        execute.assert_awaited_once()

        correct.assert_not_awaited()

@pytest.mark.asyncio
async def test_correction_workflow():

    with (
        patch(
            "backend.agent.graph.generate_node",
            new_callable=AsyncMock
        ) as generate,

        patch(
            "backend.agent.graph.validate_node",
            new_callable=AsyncMock
        ) as validate,

        patch(
            "backend.agent.graph.execute_node",
            new_callable=AsyncMock
        ) as execute,

        patch(
            "backend.agent.graph.correct_node",
            new_callable=AsyncMock
        ) as correct
    ):

        generate.return_value = {
            "sql": "SELECT customer_name FROM customers",
            "status": "generated"
        }

        validate.return_value = {
            "status": "validated"
        }

        execute.side_effect = [
            {
                "status": "failed",
                "retryable": True,
                "error": "Undefined column"
            },
            {
                "status": "completed",
                "retryable": False,
                "error": None
            }
        ]

        correct.return_value = {
            "sql": "SELECT name FROM customers",
            "retry_count": 1,
            "status": "generated"
        }

        test_graph = build_graph()

        result = await test_graph.ainvoke({
            "question": "Show customer names",
            "retry_count": 0,
            "max_retries": 2
        })

        assert result["status"] == "completed"

        assert result["retry_count"] == 1

        assert validate.await_count == 2

        assert execute.await_count == 2

        correct.assert_awaited_once()


@pytest.mark.asyncio
async def test_security_rejection():

    with (
        patch(
            "backend.agent.graph.generate_node",
            new_callable=AsyncMock
        ) as generate,

        patch(
            "backend.agent.graph.validate_node",
            new_callable=AsyncMock
        ) as validate,

        patch(
            "backend.agent.graph.execute_node",
            new_callable=AsyncMock
        ) as execute,

        patch(
            "backend.agent.graph.correct_node",
            new_callable=AsyncMock
        ) as correct
    ):

        generate.return_value = {
            "sql": "DELETE FROM customers",
            "status": "generated"
        }

        validate.return_value = {
            "status": "failed",
            "retryable": False,
            "error": "Only SELECT queries are allowed"
        }

        test_graph = build_graph()

        result = await test_graph.ainvoke({
            "question": "Delete customers",
            "retry_count": 0,
            "max_retries": 2
        })

        assert result["status"] == "failed"

        execute.assert_not_awaited()

        correct.assert_not_awaited()