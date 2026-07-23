# evals/run_eval.py

import json
from pathlib import Path

from app.agent.graph import build_graph
from app.agent.rules import find_violations

def eval_day_count(itinerary: dict, expected_days: int) -> bool:
    return len(itinerary["days"]) == expected_days


def eval_max_activities(itinerary: dict) -> bool:
    return len(find_violations(itinerary)) == 0


def main():
    test_cases = json.loads(Path("evals/test_cases.json").read_text())
    graph = build_graph()

    results = []
    for case in test_cases:
        print(f"Running: {case['name']}...")
        initial_state = {
            "destination": case["destination"],
            "days": case["days"],
            "interests": case["interests"],
            "weather": None,
            "draft_itinerary": None,
            "critic_feedback": None,
            "approved": False,
            "revision_count": 0,
            "final_itinerary": None,
        }
        result = graph.invoke(initial_state)
        itinerary = result["final_itinerary"]

        results.append({
            "name": case["name"],
            "day_count_ok": eval_day_count(itinerary, case["days"]),
            "max_activities_ok": eval_max_activities(itinerary),
            "revisions": result["revision_count"],
        })

    # Report
    print("\n=== EVAL REPORT ===")
    for r in results:
        status = "PASS" if r["day_count_ok"] and r["max_activities_ok"] else "FAIL"
        print(f"{r['name']}: {status} (days: {r['day_count_ok']}, max activities: {r['max_activities_ok']}, revisions: {r['revisions']})")

    passed = sum(1 for r in results if r["day_count_ok"] and r["max_activities_ok"])
    print(f"\n{passed}/{len(results)} scenarios passed")


if __name__ == "__main__":
    main()