# File: api_server.py
# Description: FastAPI server that orchestrates all AI agents. This is the main entry poin1
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# Import the core logic and all agent classes
from pipeline import run_content_pipeline
from agent_scout import ScoutAgent
from agent_filter import FilterAgent
from agent_strategist import StrategistAgent
from agent_writer import WriterAgent
from agent_auditor import AuditorAgent
from utils import setup_apis

from fastapi.responses import ORJSONResponse

# --- API Data Models (Pydantic) ---
# These classes define the structure of the JSON data expected from the C# client.

class PipelineConfig(BaseModel):
    """The main configuration model sent from the C# client."""
    GEMINI_API_KEY: Optional[str] = Field(None, description="API key for Google Gemini")
    OPENAI_API_KEY: Optional[str] = Field(None, description="API key for OpenAI")
    AI_MODEL: str = Field(default='gemini', description="AI model to use: 'gemini' or 'openai'")
    LANGUAGE: str = Field(default='russian', description="Language for content and audit (e.g., 'russian', 'english')")

    YOUR_NICHE: str = Field(description="The business niche for content relevance filtering.")
    BUSINESS_DESCRIPTION: str = Field(description="A detailed description of the business for topic generation.")
    TOPICS_TO_GENERATE: int = Field(default=5, description="Number of topic ideas for the Scout to generate.")

    API_PAUSE_SECONDS: int = Field(default=2, description="Pause between consecutive API calls to avoid rate limiting.")
    OUTPUT_DIR: str = Field(default="final_articles", description="Directory to save the final articles.")

    # Custom prompts for advanced control
    CUSTOM_SCOUT_PROMPT_SYSTEM: Optional[str] = None
    CUSTOM_FILTER_PROMPT_SYSTEM: Optional[str] = None
    CUSTOM_STRATEGIST_PROMPT_SYSTEM: Optional[str] = None
    CUSTOM_WRITER_PROMPT_SYSTEM: Optional[str] = None


class FilterRequest(BaseModel):
    config: PipelineConfig
    topics: List[str]


class StrategistRequest(BaseModel):
    config: PipelineConfig
    topic: str


class WriterRequest(BaseModel):
    config: PipelineConfig
    seo_brief: str
    feedback: Optional[str] = None


class AuditorRequest(BaseModel):
    config: PipelineConfig
    article: str
    seo_brief: str


# --- FastAPI Application ---
app = FastAPI(
    title="AI Multi-Agent Content Pipeline API",
    description="An API to control a pipeline of AI agents for content creation and SEO analysis.",
    default_response_class=ORJSONResponse
)


# --- Endpoints ---

@app.get("/ping")
async def ping():
    """A simple endpoint to check if the API server is running."""
    print("--- [API] Ping received ---")
    return {"status": "ok", "message": "API is running"}


@app.post("/agents/scout/run", response_model=List[str])
async def run_scout_endpoint(config: PipelineConfig):
    """Runs only the Scout Agent to generate topic ideas."""
    print("\n--- [API] Received request for Scout Agent ---")
    setup_apis(config.dict())
    scout = ScoutAgent(config.dict())
    return scout.run()


@app.post("/agents/filter/run", response_model=List[str])
async def run_filter_endpoint(request: FilterRequest):
    """Runs only the Filter Agent to find relevant topics from a given list."""
    print("\n--- [API] Received request for Filter Agent ---")
    setup_apis(request.config.dict())
    filter_agent = FilterAgent(request.config.dict())
    return filter_agent.run(request.topics)


@app.post("/agents/strategist/run", response_model=str)
async def run_strategist_endpoint(request: StrategistRequest):
    """Runs only the Strategist Agent to create an SEO brief for a topic."""
    print("\n--- [API] Received request for Strategist Agent ---")
    setup_apis(request.config.dict())
    strategist = StrategistAgent(request.config.dict())
    brief = strategist.run(request.topic)
    if not brief:
        raise HTTPException(status_code=500, detail="Strategist Agent failed to create a brief.")
    return brief


@app.post("/agents/writer/run", response_model=str)
async def run_writer_endpoint(request: WriterRequest):
    """Runs only the Writer Agent to generate an article from a brief."""
    print("\n--- [API] Received request for Writer Agent ---")
    setup_apis(request.config.dict())
    writer = WriterAgent(request.config.dict())
    article = writer.run(request.seo_brief, request.feedback)
    if not article:
        raise HTTPException(status_code=500, detail="Writer Agent failed to write an article.")
    return article


@app.post("/agents/auditor/run", response_model=Dict[str, Any])
async def run_auditor_endpoint(request: AuditorRequest):
    """Runs only the Auditor Agent to check an article."""
    print("\n--- [API] Received request for Auditor Agent ---")
    setup_apis(request.config.dict())
    auditor = AuditorAgent(request.config.dict())
    report = auditor.run(request.article, request.seo_brief)
    return report


@app.post("/pipeline/run_full", response_model=Dict[str, Any])
async def run_full_pipeline_endpoint(config: PipelineConfig):
    """Runs the entire content creation pipeline automatically."""
    print("\n--- [API] Received request for FULL PIPELINE ---")

    # Instantiate all agents and pass them to the pipeline function (Dependency Injection)
    config_dict = config.dict()
    setup_apis(config_dict)

    scout = ScoutAgent(config_dict)
    filter_agent = FilterAgent(config_dict)
    strategist = StrategistAgent(config_dict)
    writer = WriterAgent(config_dict)
    auditor = AuditorAgent(config_dict)

    result = run_content_pipeline(config_dict, scout, filter_agent, strategist, writer, auditor)

    if result.get('status') == 'error':
        raise HTTPException(status_code=500, detail=result.get('message'))
    return result

