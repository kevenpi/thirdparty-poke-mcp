#!/usr/bin/env python3
"""
Third Party - Relationship Intelligence MCP Server

Exposes biometric conversation data from Third Party to Poke,
the AI messaging assistant. When Poke detects stressful conversations,
it can proactively text the user gentle nudges and help draft repair messages.
"""

import json
import os

from fastmcp import FastMCP

mcp = FastMCP("Third Party - Relationship Intelligence")

# Load demo data
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "demo_state.json")


def load_data() -> dict:
    with open(DATA_PATH) as f:
        return json.load(f)


# ============================================================
# TOOL 1: Get recent stress events
# This is the main tool Poke calls to check if anything happened
# ============================================================
@mcp.tool()
def get_recent_stress_events(hours_back: int = 24) -> dict:
    """Check if the user had any stressful conversations recently.
    Returns a list of stress events with biometric data and conversation context.
    Call this periodically or when the user seems stressed."""

    data = load_data()
    events = data.get("stress_events", [])

    # In a real app, filter by time. For demo, return all.
    return {
        "user": data["user"]["name"],
        "period": f"last {hours_back} hours",
        "total_events": len(events),
        "events": events,
        "summary": data.get("daily_summary", ""),
        "recommendation": data.get("recommendation", ""),
    }


# ============================================================
# TOOL 2: Get relationship health summary
# Poke can use this to understand the user's relationship dynamics
# ============================================================
@mcp.tool()
def get_relationship_summary(person_name: str) -> dict:
    """Get a biometric-backed summary of the user's relationship with a specific person.
    Includes stress patterns, triggers, communication style, and trends."""

    data = load_data()
    relationships = data.get("relationships", {})

    if person_name.lower() in relationships:
        return relationships[person_name.lower()]

    return {"error": f"No data found for {person_name}"}


# ============================================================
# TOOL 3: Get conversation detail
# Deep dive into a specific conversation with biometric correlation
# ============================================================
@mcp.tool()
def get_conversation_detail(conversation_id: str) -> dict:
    """Get the full detail of a specific conversation including the transcript,
    biometric data at each message, and AI analysis of what happened."""

    data = load_data()
    conversations = data.get("conversations", {})

    if conversation_id in conversations:
        return conversations[conversation_id]

    return {"error": f"Conversation {conversation_id} not found"}


# ============================================================
# TOOL 4: Generate repair message
# Poke can draft a message to help the user repair a relationship
# ============================================================
@mcp.tool()
def suggest_repair_message(person_name: str, conversation_id: str) -> dict:
    """Based on the conversation analysis and biometric data, suggest a
    repair message the user could send to the other person. The message
    should acknowledge what happened without being overly apologetic."""

    data = load_data()
    conv = data.get("conversations", {}).get(conversation_id, {})

    if not conv:
        return {"error": "Conversation not found"}

    # Pre-computed suggestions in demo data
    return {
        "person": person_name,
        "context": conv.get("summary", ""),
        "suggested_messages": conv.get("repair_suggestions", []),
        "timing_note": conv.get("timing_advice", ""),
        "tone_guidance": conv.get("tone_guidance", ""),
    }


# ============================================================
# TOOL 5: Get stress check-in prompt
# Poke uses this to craft a personalized check-in message
# ============================================================
@mcp.tool()
def get_checkin_prompt(person_name: str) -> dict:
    """Generate a personalized check-in prompt that Poke can send to the user
    after a stressful conversation. Should be warm, not clinical. Reference
    specific biometric data to show the app is paying attention."""

    data = load_data()
    relationships = data.get("relationships", {})
    rel = relationships.get(person_name.lower(), {})

    if not rel:
        return {"error": f"No data for {person_name}"}

    return {
        "person": person_name,
        "checkin_message": rel.get("checkin_message", ""),
        "follow_up_questions": rel.get("follow_up_questions", []),
        "biometric_context": rel.get("biometric_summary", ""),
        "tone": "warm, casual, like a close friend checking in. Not clinical or therapeutic.",
    }


# Run server
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = "0.0.0.0"

    print(f"Starting Third Party MCP server on {host}:{port}")

    mcp.run(
        transport="http",
        host=host,
        port=port,
        stateless_http=True,
    )
