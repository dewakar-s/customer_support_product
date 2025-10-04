import os
import datetime
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory 

# Import your custom tools
from task.ticket_parser.ticket_parser_implementation import ticket_parser_tool_object, ticket_parser_decorator
from task.faq.faq_implementation import faq_retriever_tool_object, faq_retriever_decorator
from task.gitHub.github_implementation import profile_enricher_object, profile_enricher_decorator
from task.summazire.summazire_implementations import create_conversation_summarizer_tool , conversation_summarizer_tool
from task.ticket_action.ticket_action_implemenation import ticket_action_tool_object ,ticket_action_tool_decorator

load_dotenv()

AZURE_API_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_ENDPOINT = os.getenv("ENDPOINT_URL")
DEPLOYMENT_NAME = os.getenv("DEPLOYMENT_NAME")
API_VERSION = "2025-03-01-preview"
SESSION_ID = "cli_chat_session_1"

if not all([AZURE_API_KEY, AZURE_ENDPOINT, DEPLOYMENT_NAME]):
    print("❌ ERROR: Missing required environment variables (AZURE_OPENAI_KEY, ENDPOINT_URL, or DEPLOYMENT_NAME).")
    exit()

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
    print("Hint: Please check endpoint, deployment name, and API_VERSION in Azure portal.")
    exit()


system_instruction = (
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
)



history_store = {}
conversation_history_summarizer_tool_object = create_conversation_summarizer_tool(llm, history_store, SESSION_ID)

tools = [
    ticket_parser_tool_object, ticket_parser_decorator,
    faq_retriever_tool_object, faq_retriever_decorator,
    profile_enricher_object, profile_enricher_decorator,
    conversation_history_summarizer_tool_object, conversation_summarizer_tool,
    ticket_action_tool_object,ticket_action_tool_decorator
]


agent_prompt = ChatPromptTemplate.from_messages([
    ("system", system_instruction),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

agent = create_tool_calling_agent(llm, tools, agent_prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

agent_with_history = RunnableWithMessageHistory(
    agent_executor,
    lambda session_id: history_store.setdefault(session_id, InMemoryChatMessageHistory()),
    input_messages_key="input",
    history_messages_key="chat_history",
)

print("✅ Agent and Tool setup complete.")
print("\n--- CLI Chat Application Started ---")
print("Type 'quit' or 'exit' to end the session.")
print("------------------------------------\n")

while True:
    user_input = input("You: ")

    if user_input.lower() in ["quit", "exit"]:
        print("\n👋 Ending chat session. Goodbye!")
        break

    if not user_input.strip():
        continue

    try:
        response = agent_with_history.invoke(
            {"input": user_input},
            config={"configurable": {"session_id": SESSION_ID}},
        )
        bot_response = response["output"]
        print(f"AI: {bot_response}")

    except Exception as e:
        print(f"\n❌ An error occurred during the Agent or API call: {e}")
        print("Please try your question again.")
