import os
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory

from langchain.agents import create_agent   # ✅ Correct unified agent API

# Import your tools
from task.ticket_parser.ticket_parser_implementation import ticket_parser_tool_object, ticket_parser_decorator
from task.faq.faq_implementation import faq_retriever_tool_object, faq_retriever_decorator
from task.gitHub.github_implementation import profile_enricher_object, profile_enricher_decorator
from task.summazire.summazire_implementations import create_conversation_summarizer_tool , conversation_summarizer_tool
from task.ticket_action.ticket_action_implemenation import ticket_action_tool_object ,ticket_action_tool_decorator



# ------------------------ ENVIRONMENT VARIABLES ------------------------
load_dotenv()

AZURE_API_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_ENDPOINT = os.getenv("ENDPOINT_URL")
DEPLOYMENT_NAME = os.getenv("DEPLOYMENT_NAME")
API_VERSION = "2025-03-01-preview"
SESSION_ID = "cli_chat_session_1"

if not all([AZURE_API_KEY, AZURE_ENDPOINT, DEPLOYMENT_NAME]):
    print("❌ ERROR: Missing required environment variables.")
    exit()

# ------------------------ MODEL INITIALIZATION ------------------------
try:
    llm = AzureChatOpenAI(
        azure_endpoint=AZURE_ENDPOINT,
        openai_api_key=AZURE_API_KEY,
        openai_api_version=API_VERSION,
        azure_deployment=DEPLOYMENT_NAME,
        temperature=0.7,
    )
    print("✅ AzureChatOpenAI initialized successfully.")
except Exception as e:
    print(f"❌ Error initializing AzureChatOpenAI: {e}")
    exit()


# ------------------------ SYSTEM INSTRUCTION ------------------------
system_instruction = """
    "You are a dedicated Customer Support AI Agent. Your primary goal is to triage user requests "
    "and provide helpful, accurate information using your available tools.\n\n"

    "**Tool 1: TicketParserTool**\n"
    "➡️ Use this tool for any message that appears to be a support request, issue, bug report, "
    "or complaint that requires formal tracking. After execution, provide the user with a concise "
    "summary of the generated ticket (Title, Priority, and Tags).\n\n"

    "**Tool 2: FAQRetrieverTool**\n"
    "➡️ Use this tool whenever the user is asking a question or seeking an answer, solution, or "
    "general information from the knowledge base. Use the retrieved content to formulate a clear, "
    "helpful answer for the user.\n\n"

    "**Tool 3: TicketActionExecutorTool**\n"
    "➡️ Use this tool whenever the user asks to perform an action on an existing ticket, such as "
    "assigning it, adding a comment, or closing it. Input must include the action (assign/comment/close), "
    "ticket_id, and any relevant parameters. Return a JSON indicating status, message, and result payload.\n\n"

    "**Tool 4: ConversationSummarizerTool**\n"
    "➡️ Use this tool whenever the user explicitly asks you to summarize the conversation or past chats. "
    "Return a concise and well-structured summary.\n\n"

    "**Tool 5: CustomerProfileEnricher (Data Lookup)**\n"
    "➡️ Use this tool when the user specifically asks for public details about an entity or profile "
    "(e.g., 'What is the company of user X?'). Extract the requested profile details and present them clearly.\n\n"

    "⚠️ Always pick the correct tool based on the user's intent. "
    "Never skip tool invocation if the criteria match. "
    "After tool execution, provide a concise, user-friendly response."



"""

# ------------------------ TOOL LIST ------------------------
history_store = {}
conversation_history_summarizer_tool_object = create_conversation_summarizer_tool(llm, history_store, SESSION_ID)

tools = [
    ticket_parser_tool_object, ticket_parser_decorator,
    faq_retriever_tool_object, faq_retriever_decorator,
    profile_enricher_object, profile_enricher_decorator,
    conversation_history_summarizer_tool_object, conversation_summarizer_tool,
    ticket_action_tool_object,ticket_action_tool_decorator
]

# ------------------------ CREATE AGENT ------------------------
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_instruction,   # ✅ Here is your system prompt applied
)

# ------------------------ SETUP CHAT HISTORY ------------------------
def get_history(session_id):
    if session_id not in history_store:
        history_store[session_id] = InMemoryChatMessageHistory()
    return history_store[session_id]

agent_with_history = RunnableWithMessageHistory(
    agent,
    get_history,
    input_messages_key="messages",
    history_messages_key="chat_history",
)

print("✅ Agent Ready")
print("\n--- CLI Chat Started ---")
print("Type 'quit' to exit\n")


# ------------------------ CLI LOOP ------------------------
while True:
    user_input = input("You: ")

    if user_input.lower() in ["quit", "exit"]:
        print("\n👋 Ending chat session. Goodbye!")
        break

    if not user_input.strip():
        continue

    try:
        result = agent_with_history.invoke(
            {
                "messages": [
                    {"role": "user", "content": user_input}
                ]
            },
            config={"configurable": {"session_id": SESSION_ID}},
        )

        ai_reply = result["messages"][-1].content
        print("AI:", ai_reply)

    except Exception as e:
        print(f"\n❌ Error: {e}")
