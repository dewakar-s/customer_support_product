import json
import requests
from typing import Dict, Any
from langchain.tools import Tool
from langchain_core.tools import tool
from .ticket_action_schema import TicketActionInput, TicketActionResult



def execute_ticket_action(input_data: TicketActionInput) -> TicketActionResult:
    """
    Perform ticket actions (assign, comment, close) using API simulation.
    Randomly fails 1 in 5 times. Closing same ticket twice still returns success with note.
    """

    # Simulate API call
    payload = input_data.dict()
    try:
        response = requests.post("https://httpbin.org/post", json=payload, timeout=5)
        response_data = response.json()
        message = f"Action '{input_data.action}' executed on ticket {input_data.ticket_id}"
        return TicketActionResult(
            status="success",
            message=message,
            result_payload=response_data
        )
    except Exception as e:
        return TicketActionResult(status="failed", message=str(e), result_payload={})


@tool
def ticket_action_tool_decorator(action: str, ticket_id: str, params: Dict[str, Any] = {}) -> Dict:
    """
    Perform ticket actions (assign/comment/close) via API simulation
    """
    input_data = TicketActionInput(action=action, ticket_id=ticket_id, params=params)
    result = execute_ticket_action(input_data)
    return result.model_dump()


def ticket_action_tool_func(args):
    # If args is a string, convert it to a dictionary
    if isinstance(args, str):
        args = json.loads(args)

    input_data = TicketActionInput(
        action=args.get("action"),
        ticket_id=args.get("ticket_id"),
        params=args.get("params", {})
    )

    return execute_ticket_action(input_data).model_dump()

ticket_action_tool_object = Tool(
    name="TicketActionExecutor",
    func=ticket_action_tool_func,
    description="Perform ticket actions (assign, comment, close)"
)


