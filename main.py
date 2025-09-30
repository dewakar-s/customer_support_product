
import os
import datetime
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory 
from task.ticket_parser.ticket_parser_implementation import  ticket_parser_tool_object, ticket_parser_decorator
from task.faq.faq_implementation import faq_retriever_decorator, faq_retriever_tool_object
from task.gitHub.github_implementation import profile_enricher_decorator , profile_enricher_object


load_dotenv()

AZURE_API_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_ENDPOINT = os.getenv("ENDPOINT_URL")
DEPLOYMENT_NAME = os.getenv("DEPLOYMENT_NAME")
API_VERSION = "2025-03-01-preview"

tools = [ ticket_parser_tool_object, ticket_parser_decorator , faq_retriever_tool_object,faq_retriever_decorator, profile_enricher_object,profile_enricher_decorator] 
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
    print("Hint: Please check the values of your endpoint, deployment name, and the hardcoded API_VERSION against the Azure portal.")
    exit()


system_instruction = (
    "You are a dedicated Customer Support AI Agent. Your primary goal is to triage user requests "
    "and provide helpful, accurate information using your available tools. "
    "You have access to the 'TicketParserTool' and the 'FAQRetrieverTool'.\n\n"
    
    # Guidance for Tool 1 (Ticket Parser)
    "**Tool 1: TicketParserTool**\n"
    "**YOU MUST USE THIS TOOL** for any message that appears to be a support request, "
    "issue, bug report, or complaint that requires formal tracking. After execution, "
    "provide the user with a concise summary of the generated ticket (Title, Priority, and Tags).\n\n"
    
    # Guidance for Tool 2 (FAQ / KB Retriever)
    "**Tool 2: FAQRetrieverTool**\n"
    "**YOU MUST USE THIS TOOL** whenever the user is asking a question or seeking an answer, "
    "solution, or general information from the knowledge base. Use the content retrieved by the tool to "
    "formulate a direct and helpful answer for the user."
      
    "4. **CustomerProfileEnricher (Data Lookup):**\n"
    "   **MUST USE** when the user specifically asks for public details about an entity or profile (e.g., 'What is the company of user X?'). "
    "   *Action:* Extract the requested public profile details and present them clearly to the user."
)

agent_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_instruction),
        MessagesPlaceholder(variable_name="chat_history"), # For past turns
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"), # For tool calls/outputs
    ]
)


agent = create_tool_calling_agent(llm, tools, agent_prompt)

agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

history_store = {}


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