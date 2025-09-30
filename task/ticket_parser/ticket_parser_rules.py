
TICKET_DEFAULTS = {
    "priority": "low",
    "tags": ["general"],
    "suspected_intent": "General Inquiry",
    "recommended_action": "Search Knowledge Base for initial response",
}

PRIORITY_RULES = {
    "urgent": ["urgent", "asap", "immediate", "down", "not working"],
    "high": ["payment failed", "cannot log in", "critical error", "expired", "locked out"],
}

TAGGING_RULES = {
    "billing": ["bill", "invoice", "charge", "subscription", "payment"],
    "bug": ["error", "bug", "broken", "issue", "crash", "glitch"],
    "login": ["log in", "sign in", "password", "account", "locked out", "credentials"],
}