import re
from langchain_core.tools import StructuredTool ,Tool, tool
from langchain_core.messages import HumanMessage
from .summazire_schema import ConversationSummaryInput, SummaryOutput, Message

def get_past_conversation(session_id: str, history_store) -> ConversationSummaryInput:
    history = history_store.get(session_id)
    if not history:
        return ConversationSummaryInput(messages=[])

    messages = []
    for m in history.messages:
        if m.type == "human":
            messages.append(Message(speaker="User", text=m.content))
        elif m.type == "ai":
            messages.append(Message(speaker="AI", text=m.content))
    return ConversationSummaryInput(messages=messages)

def run_summarizer_from_history(session_id: str, history_store, llm) -> SummaryOutput:
    conv_input = get_past_conversation(session_id, history_store)

    if not conv_input.messages:
        return SummaryOutput(summary="No conversation history available", action_items=[])

    conversation_text = "\n".join([f"{m.speaker}: {m.text}" for m in conv_input.messages])

    prompt = f"""
    You are a customer support conversation summarizer.

    Conversation:
    {conversation_text}

    Task:
    1. Write a concise factual summary.
    2. Extract action items in JSON format.

    Return JSON ONLY in this schema:
    {{
      "summary": "str",
      "action_items": [
        {{"task": "str", "assignee": "str", "due": "YYYY-MM-DD or null"}}
      ]
    }}
    """

    response = llm.invoke([HumanMessage(content=prompt)]).content

    # Extract JSON
    match = re.search(r"\{.*\}", response, re.DOTALL)
    if not match:
        return SummaryOutput(summary="No valid JSON found", action_items=[])

    json_str = match.group(0)

    try:
        return SummaryOutput.model_validate_json(json_str)
    except Exception:
        return SummaryOutput(summary="Parsing failed", action_items=[])

def create_conversation_summarizer_tool(llm, history_store, session_id):
    return Tool(
        name="ConversationHistorySummarizer",
        func=lambda _: run_summarizer_from_history(session_id, history_store, llm).dict(),
        description="Summarize the entire past chat history into a concise summary with action items."
    )


@tool
def conversation_summarizer_tool(session_id: str, history_store, llm) -> dict:
    """
    Summarize the entire past chat history into a concise summary with action items.
    Returns a dictionary with 'summary' and 'action_items'.
    """
    return run_summarizer_from_history(session_id, history_store, llm).model_dump()
