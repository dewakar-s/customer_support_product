
import requests
import json
from typing import Dict, Any
from langchain_core.tools import StructuredTool, tool

# NOTE: Update the import path if necessary
from .git_schema import ProfileEnricherInput, ProfileOutput 

# Configuration
GITHUB_API_URL = "https://api.github.com/users/{username}"
# Note: GitHub APIs highly recommend setting a User-Agent header
HEADERS = {'User-Agent': 'LangChainTool-ProfileEnricher'}

# --- Core Action Logic ---

def profile_enricher_logic(username: str) -> Dict[str, Any]:
    """
    Core logic to fetch a public GitHub profile and return normalized data.
    Handles API rate limits and missing fields.
    """
    print("="*40)
    print(f"[Tool 4 - Profile Enricher] Fetching profile for: {username}")
    
    api_endpoint = GITHUB_API_URL.format(username=username)
    
    # Define a default output structure for failures/not found
    default_output = {
        "username": username,
        "public_repos": 0,
        "followers": 0,
        "company": None,
        "location": None
    }

    try:
        response = requests.get(api_endpoint, headers=HEADERS, timeout=5)
        
        # 1. Error Scenario: API Rate Limit (Status 403 Forbidden)
        if response.status_code == 403:
            if 'X-RateLimit-Remaining' in response.headers and response.headers['X-RateLimit-Remaining'] == '0':
                return {
                    "status": "failed",
                    "message": "API Rate Limit Exceeded. Cannot fetch profile at this time.",
                    "result_payload": default_output
                }
            
        # 2. Error Scenario: User Not Found (Status 404)
        if response.status_code == 404:
            print(f"[Tool 4 - Profile Enricher] WARNING: User '{username}' not found.")
            return {
                "status": "success",
                "message": f"User '{username}' not found. Returning default profile.",
                "result_payload": default_output
            }
        
        # 3. Successful Fetch (Status 200)
        response.raise_for_status() # Catches any other bad status (like 500)
        profile_data = response.json()
        
        # Normalize and map the received data
        normalized_data = {
            "username": profile_data.get('login', username),
            "public_repos": profile_data.get('public_repos', 0),
            "followers": profile_data.get('followers', 0),
            "company": profile_data.get('company'),      # Handles null correctly
            "location": profile_data.get('location')     # Handles null correctly
        }

        # Validate the normalized output against the Pydantic schema
        validated_output = ProfileOutput(**normalized_data)
        
        print(f"[Tool 4 - Profile Enricher] SUCCESS: Profile fetched for {username}.")
        return {
            "status": "success",
            "message": "Customer profile successfully enriched.",
            "result_payload": validated_output.model_dump()
        }

    except requests.RequestException as e:
        # Handles network or general API errors
        print(f"[Tool 4 - Profile Enricher] ERROR: Network/API failure. Details: {e}")
        return {
            "status": "failed",
            "message": f"Network or general API error: {e}",
            "result_payload": default_output
        }
    except Exception as e:
        # Handles Pydantic validation failures or unexpected errors
        print(f"[Tool 4 - Profile Enricher] CRITICAL ERROR: {e}")
        return {
            "status": "failed",
            "message": f"Internal processing error: {e}",
            "result_payload": default_output
        }
    finally:
        print("="*40)


# --- Implementation A: @tool Decorator Style ---

@tool(args_schema=ProfileEnricherInput)
def profile_enricher_decorator(username: str) -> Dict[str, Any]:
    """
    Fetches public profile data (repos, followers, location) for a given GitHub username.
    """
    # Calls the core logic function directly
    return profile_enricher_logic(username=username)


# --- Implementation B: StructuredTool (Tool() Object Style) ---

profile_enricher_object = StructuredTool.from_function(
    name="CustomerProfileEnricher",
    description=(
        "Fetches public profile data (repos, followers, location) for a given username "
        "using the GitHub API to enrich a customer's profile."
    ),
    func=profile_enricher_logic,
    args_schema=ProfileEnricherInput 
)