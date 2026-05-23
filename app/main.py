"""MiMo Real Estate Intelligence Engine -- FastAPI application entry point."""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from config.settings import settings
from app.kernel.agent_kernel import AgentKernel

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Kernel (module-level so routers can import it)
# ---------------------------------------------------------------------------
kernel = AgentKernel()


def _register_agents() -> None:
    from app.agents.property_scout import PropertyScoutAgent
    from app.agents.valuation_agent import ValuationAgent
    from app.agents.risk_agent import RiskAgent
    from app.agents.negotiation_agent import NegotiationAgent
    from app.agents.mortgage_agent import MortgageAgent
    from app.agents.legal_agent import LegalAgent
    from app.agents.portfolio_agent import PortfolioAgent

    kernel.register_agent("PropertyScout", PropertyScoutAgent(kernel))
    kernel.register_agent("Valuation", ValuationAgent(kernel))
    kernel.register_agent("Risk", RiskAgent(kernel))
    kernel.register_agent("Negotiation", NegotiationAgent(kernel))
    kernel.register_agent("Mortgage", MortgageAgent(kernel))
    kernel.register_agent("Legal", LegalAgent(kernel))
    kernel.register_agent("Portfolio", PortfolioAgent(kernel))


# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    _register_agents()
    kernel.initialize()
    logger.info(
        "%s v%s started with %d agents",
        settings.APP_NAME,
        settings.APP_VERSION,
        len(kernel.list_agents()),
    )
    yield
    logger.info("Shutting down")


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
from app.routers.real_estate import router as re_router  # noqa: E402

app.include_router(re_router)


# ---------------------------------------------------------------------------
# Root & health
# ---------------------------------------------------------------------------

@app.get("/", tags=["root"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "status": "/health",
    }


@app.get("/health", tags=["health"])
async def health():
    return {
        "status": "healthy",
        "agents": len(kernel.list_agents()),
        "kernel_initialized": kernel.get_status()["initialized"],
    }


# ---------------------------------------------------------------------------
# Dashboard (static HTML)
# ---------------------------------------------------------------------------

DASHBOARD_PATH = Path(__file__).resolve().parent.parent / "dashboard" / "index.html"


@app.get("/dashboard", response_class=HTMLResponse, tags=["dashboard"])
async def dashboard():
    if DASHBOARD_PATH.exists():
        return HTMLResponse(content=DASHBOARD_PATH.read_text())
    return HTMLResponse(content="<h1>Dashboard not found</h1>", status_code=404)
