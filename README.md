# Trip Itinerary Agent
LangGraph agent that plans day-by-day travel itineraries with a self-correction loop.

## Stack
- LangGraph (agent orchestration)
- LangChain + OpenAI (LLM)
- OpenWeatherMap (weather tool)
- LangSmith (tracing & eval)
- pytest (tests)
- GitHub Actions (CI)
- Docker (containerization)

## How it works
```
START → weather → planner → critic ──approved──→ finalizer → END
                     ↑          │
                     └─ revise ─┘
                   (max 3 revisions, then graceful finalize)
```

## Key concepts demonstrated
- LangGraph StateGraph with typed state (TypedDict)
- Conditional edge: critic approves / requests revision / gracefully degrades at MAX_REVISIONS
- Real tool call: OpenWeatherMap 5-day forecast, aggregated per-day
- Pure-Python critic (0 tokens, 0ms — LLM only where needed)
- Eval harness: 4 scenarios, deterministic metrics (day count, max activities)
- LangSmith tracing, pytest (5 tests), GitHub Actions CI, Docker

## Setup & usage

```bash
# 1. Install
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure — copy .env.example to .env and fill in:
#    OPENAI_API_KEY, OPENWEATHER_API_KEY, LANGCHAIN_API_KEY

# 3. Run the agent
python -m app.main

# 4. Run tests / eval
pytest tests/ -v
python -m evals.run_eval

# 5. Docker
docker build -t trip-agent .
docker run --env-file .env trip-agent
```

## Eval results

| Scenario | Destination | Days | Day count | Max activities | Revisions | Result |
|----------|-------------|------|-----------|----------------|-----------|--------|
| paris_short | Paris | 2 | ✅ | ✅ | 0 | PASS |
| tokyo_long | Tokyo | 5 | ✅ | ✅ | 0 | PASS |
| new_york_medium | New York | 4 | ✅ | ✅ | 0 | PASS |
| rome_short | Rome | 1 | ✅ | ✅ | 0 | PASS |

**4/4 scenarios passed** — deterministic metrics, run via `python -m evals.run_eval`

## LangSmith Tracing
Every run is traced end-to-end — node latencies, token usage and cost:
![LangSmith trace](docs/langsmith_trace.png)