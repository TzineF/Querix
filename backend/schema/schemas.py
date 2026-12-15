from typing import Literal
from pydantic import BaseModel, Field


class SchemaColumn(BaseModel):

    name: str
    type: str
    nullable: bool = True
    primary_key: bool = False
    sample_values: list[str] = Field(default_factory=list)


class SchemaForeignKey(BaseModel):

    columns: list[str]
    ref_table: str
    ref_columns: list[str]


class SchemaIndex(BaseModel):

    name: str
    columns: list[str]
    unique: bool


class SchemaTable(BaseModel):

    schema_name: str | None = None
    name: str
    kind: Literal["table", "view"]
    row_count: int | None = None

    columns: list[SchemaColumn] = Field(default_factory=list)
    foreign_keys: list[SchemaForeignKey] = Field(default_factory=list)
    indexes: list[SchemaIndex] = Field(default_factory=list)

    @property
    def qualified(self) -> str:

        if self.schema_name:
            return f"{self.schema_name}.{self.name}"

        return self.name


