# tools/ticket_parser_schemas.py

from pydantic import BaseModel, Field, ValidationError, field_validator 
from typing import Optional, List, Literal


class SessionIdBase(BaseModel):
    session_id: Optional[str] = None
    

class TicketParserInput(SessionIdBase):
    """Defines the input required to run the Ticket Parser tool."""
    raw_text: str = Field(..., description="The full support message text from the user.")
    source: Optional[str] = Field(None, description="The origin channel (e.g., 'email', 'chat', 'webform').")
    timestamp: Optional[str] = Field(None, description="The time the message was received.")

class TicketParserOutput(BaseModel):
    """Defines the structured ticket JSON output."""
    ticket_id: str = Field(..., description="A unique identifier generated for the ticket.")
    title: str = Field(..., description="A brief summary of the issue.")
    description: str = Field(..., description="The full, original text of the message.")
    
    priority: Literal['low', 'medium', 'high', 'urgent'] = Field(..., description="The urgency level (low|medium|high|urgent).")
    
    tags: List[str] = Field(..., description="Relevant keywords (e.g., 'billing', 'bug', 'login').")
    suspected_intent: str = Field(..., description="What the user is trying to achieve.")
    recommended_action: str = Field(..., description="The suggested next step for the support agent.")

    @field_validator('priority') 
    @classmethod
    def validate_priority_rule(cls, value): # 'value' is the new 'v'
        """Validates that the priority is set to an allowed value."""
        
        # The logic inside remains the same
        if value not in ['low', 'medium', 'high', 'urgent']:
            raise ValueError(f"Priority '{value}' is invalid. Must be 'low', 'medium', 'high', or 'urgent'.")
        return value
