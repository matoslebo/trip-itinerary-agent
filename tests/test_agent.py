from app.agent.nodes import critic_node
from app.agent.graph import route_after_critic
from app.agent.state import MAX_REVISIONS


def make_state(**overrides) -> dict:
    """Minimal valid state with sensible defaults for tests."""
    state = {
        "destination": "Paris",
        "days": 2,
        "interests": ["food"],
        "weather": None,
        "draft_itinerary": None,
        "critic_feedback": None,
        "approved": False,
        "revision_count": 0,
        "final_itinerary": None,
    }
    state.update(overrides)
    return state

def test_critic_approves_valid_itinerary():
    state = make_state(
        draft_itinerary={
            "days": [
                {"day": 1, "activities": ["Louvre", "Eiffel Tower"]},
                {"day": 2, "activities": ["Notre Dame"]},
            ]
        }
    )
    result = critic_node(state)
    assert result["approved"] is True
    assert result["critic_feedback"] is None


def test_critic_rejects_too_many_activities():
    state = make_state(
        draft_itinerary={
            "days": [
                {"day": 1, "activities": ["Louvre", "Eiffel Tower", "Notre Dame", "Seine Cruise"]},
                {"day": 2, "activities": ["Montmartre"]},
            ]
        }
    )
    result = critic_node(state)
    assert result["approved"] is False
    assert result["revision_count"] == 1
    assert "Day 1" in result["critic_feedback"]


def test_route_after_critic_finalizes_if_approved():
    state = make_state(approved=True)
    assert route_after_critic(state) == "finalize"

def test_route_finalize_at_max_revisions():
    state = make_state(revision_count=MAX_REVISIONS)
    assert route_after_critic(state) == "finalize"

def test_route_revise_when_not_approved():
    state = make_state(approved=False, revision_count=1)
    assert route_after_critic(state) == "revise"