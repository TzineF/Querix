import asyncio

from backend.agent.service import run_agent


async def main():

    print("LangGraph SQLAgent")
    print("Type 'exit' to close.")

    while True:

        question = input(
            "\nAsk your database: "
        ).strip()

        if question.lower() in ("exit", "quit"):

            break

        if not question:

            continue

        try:

            result = await run_agent(question)

            print("\nStatus:", result["status"])

            print(
                "Retries:",
                result["retry_count"]
            )

            generation = result.get("generation")

            if generation:

                print("\nGenerated SQL:")
                print(generation.sql)

                print("\nExplanation:")
                print(generation.explanation)

            execution = result.get("execution")

            if execution:

                print("\nExecuted SQL:")
                print(execution.sql)

                print("\nResults:")

                print(
                    execution.model_dump_json(
                        indent=2
                    )
                )

            else:

                print(
                    "\nError:",
                    result.get("error")
                )

        except Exception as exc:

            print(
                "Unexpected error:",
                type(exc).__name__
            )


if __name__ == "__main__":

    asyncio.run(main())

