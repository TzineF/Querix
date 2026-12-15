from datetime import date, datetime, time
from decimal import Decimal
from uuid import UUID


def serialize_value(value):

    if isinstance(value, Decimal):

        return str(value)

    if isinstance(value, (date, datetime, time)):

        return value.isoformat()

    if isinstance(value, UUID):

        return str(value)

    if isinstance(value, dict):

        return {
            key: serialize_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):

        return [
            serialize_value(item)
            for item in value
        ]

    return value


def serialize_rows(
    rows: list[dict]
) -> list[dict]:

    return [
        serialize_value(row)
        for row in rows
    ]