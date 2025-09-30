
from pydantic import BaseModel, Field
from typing import Optional, List

# --- 1. Input Schema ---

class FAQRetrieverInput(BaseModel):
    query: str = Field(..., description="The user's question or search query for the FAQ/KB.")
    k: int = Field(2, description="The maximum number of relevant KB entries to return (top-k). Defaults to 2.")


# --- 2. Output Structure (Single Entry) ---

class KBEntry(BaseModel):
    id: str = Field(..., description="Unique identifier for the KB entry (e.g., 'faq-1').")
    title: str = Field(..., description="The title of the FAQ entry.")
    content: str = Field(..., description="The full content or body of the FAQ entry.")
    score: float = Field(..., description="The relevance score (0.0 to 1.0) indicating how well the content matches the query.")


