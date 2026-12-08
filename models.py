from pydantic import BaseModel, Field


class Analysis(BaseModel):
    is_data_question: bool = Field(
        description="False for greetings, goodbyes, chit-chat, or anything not answerable from the database"
    )
    is_ambiguous: bool = Field(
        description="True only if different reasonable interpretations give different results"
    )
    ambiguity_reason: str | None = None
    clarifying_question: str | None = None
    options: list[str] = Field(default_factory=list, description="2-4 concrete interpretations")


class SQLResult(BaseModel):
    sql: str = Field(description="A single PostgreSQL SELECT query")
    assumptions: list[str] = Field(default_factory=list)


class FinalAnswer(BaseModel):
    answer: str