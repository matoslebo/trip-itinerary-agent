
from pydantic import BaseModel, Field


class DayPlan(BaseModel):
    """A single day's plan in the itinerary."""
    day: int = Field(..., description="Day number, starting from 1")
    activities: list[str] = Field(
        ...,
        description="List of activities for this day (max 3)",
    )


class Itinerary(BaseModel):
    """Complete multi-day trip itinerary."""
    days: list[DayPlan] = Field(
        ...,
        description="Day-by-day plan for the trip",
    )