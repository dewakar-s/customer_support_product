
import random
import json
from typing import Optional
from langchain_core.tools import StructuredTool, tool
from .ticket_parser_scehma import TicketParserInput, TicketParserOutput
from .ticket_parser_rules import TICKET_DEFAULTS, PRIORITY_RULES, TAGGING_RULES

def ticket_parser_logic(raw_text: str, source: Optional[str] = None, timestamp: Optional[str] = None) -> dict:
    """
    Core logic to parse raw text into a structured ticket dictionary using a rule-based approach.
    """
    print("="*40)
    print("[Tool 1 - Parser Logic] Parser Type: Rule-Based (Keyword Matching)")
    print(f"[Tool 1 - Parser Logic] Input: Source='{source}'")
    
    ticket_data = TICKET_DEFAULTS.copy()
    norm_text = raw_text.lower()
    
    # Set basic fields
    ticket_data["description"] = raw_text
    ticket_data["ticket_id"] = f"TKT-{random.randint(10000, 99999)}"
    title = raw_text.split('\n')[0][:80].strip()
    ticket_data["title"] = title if title else "Uncategorized Support Issue"

    # 2. Apply Priority Rules
    current_priority = TICKET_DEFAULTS["priority"]
    for p_level, keywords in PRIORITY_RULES.items():
        if any(keyword in norm_text for keyword in keywords):
            current_priority = p_level
            break
    ticket_data["priority"] = current_priority

    # 3. Apply Tagging Rules
    current_tags = set(TICKET_DEFAULTS["tags"])
    for tag_name, keywords in TAGGING_RULES.items():
        if any(keyword in norm_text for keyword in keywords):
            current_tags.add(tag_name)
    ticket_data["tags"] = list(current_tags)

    # 4. Validate output and handle errors gracefully (never crash)
    try:
        validated_output = TicketParserOutput(**ticket_data)
        result_dict = validated_output.model_dump()
        print("[Tool 1 - Parser Logic] SUCCESS: Output validated against Pydantic schema.")
        return result_dict
    except Exception as e:
        # Handle the Error Scenario: Validation failed (e.g., invalid priority string)
        print(f"[Tool 1 - Parser Logic] ERROR: Failed validation. Details: {e}")
        return {
            "status": "failed",
            "message": "Ticket parsing failed due to internal validation error.",
            "error_details": str(e)
        }
    finally:
        print("="*40)


ticket_parser_tool_object = StructuredTool.from_function(
    name="TicketParserTool",
    description=(
        "Turns raw support message text into a standard ticket JSON schema. "
        "Use this tool to categorize and structure an incoming support request from raw text."
    ),

    func=ticket_parser_logic, 
    args_schema=TicketParserInput 
)

@tool(args_schema=TicketParserInput)
def ticket_parser_decorator(raw_text: str, source: Optional[str] = None, timestamp: Optional[str] = None) -> dict:
    
    return ticket_parser_logic(raw_text=raw_text, source=source, timestamp=timestamp)