from app.agent.state import MAX_ACTIVITIES_PER_DAY


def find_violations(itinerary: dict) -> list[str]:
    """Return list of rule violations (empty list = all rules pass)."""
    violations = []
    for day in itinerary["days"]:
        if len(day["activities"]) > MAX_ACTIVITIES_PER_DAY:
            violations.append(
                f"Day {day['day']} has {len(day['activities'])} activities (max {MAX_ACTIVITIES_PER_DAY})"
            )
    return violations