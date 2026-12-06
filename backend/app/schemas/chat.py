from pydantic import BaseModel, ConfigDict, Field

from app.services.insights import Language


class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    bill_id: int | None = None
    language: Language = "en"


class Source(BaseModel):
    source: str       # file name
    excerpt: str      # the passage that was used
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    answered_from_knowledge_base: bool


class ChatMessage(BaseModel):
    """One saved message of a conversation."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str          # "user" or "assistant"
    text: str
    sources: list[Source] | None = None