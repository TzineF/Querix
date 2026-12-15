import pytest

from backend.sql.parser import (
    parse_response,
    SQLParsingError
)


def test_valid_response():

    response = """
    {
        "sql": "SELECT COUNT(*) FROM customers;",
        "explanation": "Counts customers."
    }
    """

    result = parse_response(response)

    assert result.sql == "SELECT COUNT(*) FROM customers;"
    assert result.explanation == "Counts customers."


def test_invalid_json():

    with pytest.raises(SQLParsingError):

        parse_response("This is not JSON")


def test_missing_explanation():

    response = '{"sql": "SELECT 1;"}'

    with pytest.raises(SQLParsingError):

        parse_response(response)


def test_null_sql():

    response = """
    {
        "sql": null,
        "explanation": "Cannot answer the question."
    }
    """

    result = parse_response(response)

    assert result.sql is None


def test_empty_sql():

    response = """
    {
        "sql": "",
        "explanation": "Empty query."
    }
    """

    with pytest.raises(SQLParsingError):

        parse_response(response)


def test_markdown_fences():

    response = """
    ```json
    {
        "sql": "SELECT 1;",
        "explanation": "Test query."
    }
    ```
    """

    result = parse_response(response)

    assert result.sql == "SELECT 1;"