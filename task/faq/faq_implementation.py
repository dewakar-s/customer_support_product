import requests
import random
import json
from typing import List, Dict
from langchain_core.tools import StructuredTool, tool

# NOTE: Update the import path below if your file structure is different 
# (e.g., from .faq_retriever_schemas import ...)
from .faq_scehma import FAQRetrieverInput, KBEntry 

# Configuration
KB_API_ENDPOINT = "https://jsonplaceholder.typicode.com/posts"

# --- Core Retrieval Logic ---

def faq_retriever_logic(query: str, k: int = 2) -> List[Dict]:
    """
    Core logic to fetch mock KB data, simulate a search, and return top-k results.
    """
    print("="*40)
    print(f"[Tool 2 - Retriever Logic] Query: '{query}' | Top-K: {k}")
    
    normalized_query = query.lower()
    
    # 1. API Call and Error Handling
    try:
        response = requests.get(KB_API_ENDPOINT, timeout=10)
        response.raise_for_status() # Raises an HTTPError for bad responses (4xx or 5xx)
        posts = response.json()
        print(f"[Tool 2 - Retriever Logic] SUCCESS: Fetched {len(posts)} mock KB entries.")
    
    except requests.RequestException as e:
        # Handles network issues, timeouts, or bad HTTP status codes
        print(f"[Tool 2 - Retriever Logic] ERROR: API call failed. Details: {e}")
        # Return a standard failure message or empty list upon API error
        return []

    # 2. Search Simulation, Scoring, and Filtering
    all_results: List[dict] = []
    
    for post in posts:
        post_title = post.get('title', '').lower()
        post_body = post.get('body', '').lower()
        
        # Simple simulation: Check if any word in the query is in the title or body
        is_relevant = any(word in post_title or word in post_body for word in normalized_query.split())

        if is_relevant:
            # High score for a match (Simulates a good TF-IDF hit)
            score = round(random.uniform(0.8, 1.0), 2)
        else:
            # Low score for non-matches (Handles "Query is too short or unrelated" scenario)
            score = round(random.uniform(0.3, 0.7), 2)

        # Structure the data to match the KBEntry schema
        result_entry = {
            "id": f"faq-{post['id']}",
            "title": post['title'],
            "content": post['body'],
            "score": score
        }
        all_results.append(result_entry)

    # 3. Final Filtering and Validation
    
    # Sort by score in descending order
    all_results.sort(key=lambda x: x['score'], reverse=True)
    
    # Slice to return only the top 'k' results
    final_results = all_results[:k]

    # Empty KB Check (returns [] if no results, fulfilling the requirement)
    if not final_results:
        print("[Tool 2 - Retriever Logic] WARNING: No relevant entries found. Returning empty list.")
        
    # Final Pydantic validation (optional but good practice to ensure structure)
    try:
        # Validate each entry against KBEntry schema before returning
        [KBEntry(**res) for res in final_results]
        print(f"[Tool 2 - Retriever Logic] SUCCESS: Returning {len(final_results)} validated entries.")
        return final_results
    except Exception as e:
        print(f"[Tool 2 - Retriever Logic] ERROR: Final output validation failed: {e}")
        return []
    finally:
        print("="*40)


# --- Implementation A: @tool Decorator Style ---

@tool(args_schema=FAQRetrieverInput)
def faq_retriever_decorator(query: str, k: int = 2) -> List[Dict]:
    """
    Given a user query, retrieves the top-k most relevant FAQ or Knowledge Base entries 
    by querying a mock API and simulating relevance scoring.
    """
    # Calls the core logic function directly
    return faq_retriever_logic(query=query, k=k)


# --- Implementation B: StructuredTool (Tool() Object Style) ---

faq_retriever_tool_object = StructuredTool.from_function(
    name="FAQRetrieverTool",
    description=(
        "Retrieves the top-k most relevant FAQ or Knowledge Base entries given a user query. "
        "Use this tool to find documented solutions or answers for customer questions."
    ),
    # Points directly to the core logic function
    func=faq_retriever_logic,
    args_schema=FAQRetrieverInput 
)