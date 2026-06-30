# app/agent/state.py

from typing import TypedDict, Optional


class TripState(TypedDict):
    """
    Shared state for the trip itinerary agent.
    
    Lifecycle:
    1. Input fields populated from CLI
    2. Tool node populates weather
    3. Planner node populates draft_itinerary
    4. Critic node populates critic_feedback (or sets approved=True)
    5. If needs revision, planner re-runs (revision_count incremented)
    6. If approved, finalizer copies draft to final_itinerary
    """
    # Input (set once at start)
    destination: str
    days: int
    interests: list[str]
    
    # Working state (filled by nodes)
    weather: Optional[dict]
    draft_itinerary: Optional[dict]
    critic_feedback: Optional[str]
    approved: bool
    revision_count: int
    
    # Output (final)
    final_itinerary: Optional[dict]


# Configuration constants
MAX_REVISIONS = 3
MAX_ACTIVITIES_PER_DAY = 3