from backend.sql.prompt import generate_messages


def test_message_count():

    messages = generate_messages(
        question="How many customers?",
        schema="Table: customers"
    )

    assert len(messages) == 2


def test_message_roles():

    messages = generate_messages(
        question="How many customers?",
        schema="Table: customers"
    )

    assert messages[0].role == "system"
    assert messages[1].role == "user"


def test_question_in_prompt():

    question = "How many customers?"

    messages = generate_messages(
        question=question,
        schema="Table: customers"
    )

    assert question in messages[1].content


def test_schema_in_prompt():

    schema = "Table: customers, Column: id"

    messages = generate_messages(
        question="How many customers?",
        schema=schema
    )

    assert schema in messages[1].content