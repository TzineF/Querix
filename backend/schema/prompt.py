from backend.schema.schemas import SchemaTable


def render_table(table: SchemaTable) -> str:

    lines = [
        f"- {table.qualified} ({table.kind})"
    ]

    references = {}

    for fk in table.foreign_keys:

        if len(fk.columns) == 1 and len(fk.ref_columns) == 1:

            references[fk.columns[0]] = (
                f"{fk.ref_table}.{fk.ref_columns[0]}"
            )

    for column in table.columns:

        line = f"    {column.name} {column.type}"

        if column.primary_key:

            line += " PK"

        if column.name in references:

            line += f" -> {references[column.name]}"

        lines.append(line)

    return "\n".join(lines)


def render_schema(tables: list[SchemaTable]) -> str:

    rendered_tables = [
        render_table(table)
        for table in tables
    ]

    return "Tables:\n" + "\n".join(rendered_tables)