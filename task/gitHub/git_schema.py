from pydantic import BaseModel, Field
from typing import Optional

# --- Input Schema ---

class ProfileEnricherInput(BaseModel):
    """Defines the input required to fetch a GitHub user profile."""
    username: str = Field(..., description="The GitHub username (e.g., 'google' or 'microsoft').")

# --- Output Schema ---

class ProfileOutput(BaseModel):
    """Defines the normalized customer profile output from the GitHub API."""
    username: str = Field(..., description="The GitHub username provided.")
    public_repos: int = Field(0, description="The number of public repositories owned by the user.")
    followers: int = Field(0, description="The number of followers the user has.")
    company: Optional[str] = Field(None, description="The user's declared company (can be null).")
    location: Optional[str] = Field(None, description="The user's declared location (can be null).")