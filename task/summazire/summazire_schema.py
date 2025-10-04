from pydantic import BaseModel, Field
from typing import List, Optional

# --- Input Schema ---
class Message(BaseModel):
    speaker: str = Field(..., description="The name of the person speaking.")
    text: str = Field(..., description="The content of the message.")

class ConversationSummaryInput(BaseModel):
    """Input for the ConversationSummarizerTool."""
    messages: List[Message] = Field(
        ..., description="List of conversation messages with speaker and text."
    )

# --- Output Schemas ---
class ActionItem(BaseModel):
    """Schema for a single action item extracted from the conversation."""
    task: str = Field(..., description="The specific action or task to be performed.")
    assignee: str = Field(..., description="The person or team responsible for the task.")
    due: Optional[str] = Field(
        None,
        description="The due date in YYYY-MM-DD format, 'ASAP', or null if unavailable."
    )

class SummaryOutput(BaseModel):
    """The final, structured output schema for the Conversation Summarizer Tool."""
    summary: str = Field(..., description="A concise, factual summary of the entire conversation.")
    action_items: List[ActionItem] = Field(
        default_factory=list,
        description="A list of all explicit action items identified in the discussion."
    )
