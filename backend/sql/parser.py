import json
import re

from pydantic import ValidationError

from backend.sql.schemas import SQLGeneration


class SQLParsingError(Exception):

    pass


def parse_response(text: str) -> SQLGeneration:

    text = text.strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    try:

        data = json.loads(text)

    except json.JSONDecodeError as exc:

        raise SQLParsingError(
            "LLM returned invalid JSON"
        ) from exc

    try:

        result = SQLGeneration.model_validate(data)

    except ValidationError as exc:

        raise SQLParsingError(
            "LLM response does not match the expected schema"
        ) from exc

    if result.sql is not None:

        result.sql = result.sql.strip()

        if not result.sql:

            raise SQLParsingError(
                "Generated SQL is empty"
            )

    return result