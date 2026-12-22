import asyncio
import os
import pathlib
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger


_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from dotenv import load_dotenv
load_dotenv()

from api.middleware import install_middleware
from api.routers import chat as chat_router
from api.routers import chat_sessions as chat_sessions_router
from api.routers import health as health_router
from api.routers import patients as patients_router
from api.routers import voice as voice_router
from api.routers.tools import cag as cag_router
from api.routers.tools import crawl as crawl_router
from api.routers.tools import crm as crm_router
from api.routers.tools import memory as memory_router
from api.routers.tools import rag as rag_router
from api.routers.tools import web as web_router


@asynccontextmanager
async def lifespan(app:FastAPI):
    logger.info("Started Nawaloka Health Assistant  API")

    from agents.orchestrator import build_agent
    from agents.prompts.agent_prompts import LANGFUSE_PROMPT_NAMES as AGENT_PROMPTS
    from memory.prompts import LANGFUSE_PROMPT_NAMES as MEMORY_PROMPTS
    from infrastructure.llm.embeddings import get_default_embeddings, get_local_embedder
    from infrastructure.observability import prefetch_prompts
    from services.chat_service.cag_cache import CAGCache