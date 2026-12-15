
from getpass import getpass

from sqlagent_sdk import SQLAgentClient


def main():

    token = getpass("Enter Neon access token: ")

    with SQLAgentClient(token=token) as client:

        print("Health:", client.health())

        conversation = client.create_conversation(
            "Python SDK test"
        )

        result = client.query(
            "How many customers are from Bangladesh?",
            conversation_id=conversation["id"]
        )

        print("Status:", result["status"])
        print("SQL:", result["sql"])
        print("Execution:", result["execution"])

        print("Dashboard:", client.dashboard())


if __name__ == "__main__":

    main()
