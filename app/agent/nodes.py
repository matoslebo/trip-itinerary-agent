from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.agent.state import TripState, MAX_ACTIVITIES_PER_DAY
from app.agent.tools import get_weather_forecast
from app.models.schemas import Itinerary

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
planner_parser = JsonOutputParser(pydantic_object=Itinerary)

planner_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert travel planner. Create a day-by-day itinerary.

    Rules:
    - Maximum 3 activities per day
    - Match activities to the traveler's interests
    - Consider the weather forecast: prefer indoor activities on rainy days

    {format_instructions}"""),
        ("human", """Plan a trip:

    DESTINATION: {destination}
    DAYS: {days}
    INTERESTS: {interests}

    WEATHER FORECAST:
    {weather}

    {revision_note}"""),
    ])

planner_chain = planner_prompt | llm | planner_parser

def weather_node(state: TripState) -> dict:
    """
    Fetch weather forecast for the destination and store it in state.
    """
    weather = get_weather_forecast(state["destination"], state["days"])
    
    return {"weather": weather}

def planner_node(state: TripState) -> dict:

    feedback = state.get("critic_feedback")
    if feedback:
        revision_note = f"REVISION REQUESTED. Fix these issues:\n{feedback}"
    else:
        revision_note = ""

    result = planner_chain.invoke({
        "destination": state["destination"],
        "days": state["days"],
        "interests": state["interests"],
        "weather": state["weather"],
        "revision_note": revision_note,
        "format_instructions": planner_parser.get_format_instructions(),
    })

    return {"draft_itinerary": result}

def critic_node(state: TripState) -> dict:
    """
    Check the max-activities-per-day rule. Approve or request revision.
    """
    draft = state["draft_itinerary"]

    violations = []
    for day in draft["days"]:
        if len(day["activities"]) > MAX_ACTIVITIES_PER_DAY:
            violations.append(
                f"Day {day['day']} has {len(day['activities'])} activities (max {MAX_ACTIVITIES_PER_DAY})"
            )

    if violations:
        return {
            "approved": False,
            "critic_feedback": "\n".join(violations),
            "revision_count": state.get("revision_count", 0) + 1,
        }

    return {
        "approved": True,
        "critic_feedback": None,
    }

def finalizer_node(state: TripState) -> dict:
    """
    Copy the approved draft to final_itinerary.
    """
    return {"final_itinerary": state["draft_itinerary"]}