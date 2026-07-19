# app/main.py

from app.agent.graph import build_graph


def main():
    graph = build_graph()

    initial_state = {
        "destination": "Paris",
        "days": 3,
        "interests": ["museums", "food"],
        "weather": None,
        "draft_itinerary": None,
        "critic_feedback": None,
        "approved": False,
        "revision_count": 0,
        "final_itinerary": None,
    }

    result = graph.invoke(initial_state)

    print("=== FINAL ITINERARY ===")
    for day in result["final_itinerary"]["days"]:
        print(f"\nDay {day['day']}:")
        for activity in day["activities"]:
            print(f"  - {activity}")

    print(f"\nRevisions needed: {result['revision_count']}")


if __name__ == "__main__":
    main()