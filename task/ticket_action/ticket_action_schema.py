
import random
import requests
from pydantic import BaseModel
from typing import Dict, Any
from langchain.tools import Tool
from langchain_core.tools import tool
# -------------------------------
# Pydantic input schema
# -------------------------------
class TicketActionInput(BaseModel):
    action: str  # "assign", "comment", "close"
    ticket_id: str
    params: Dict[str, Any] = {}

# -------------------------------
# Pydantic output schema
# -------------------------------
class TicketActionResult(BaseModel):
    status: str  # "success" or "failed"
    message: str
    result_payload: Dict[str, Any]