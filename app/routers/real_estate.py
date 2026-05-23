"""API routes for the MiMo Real Estate Intelligence Engine."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field


router = APIRouter(prefix="/api/v1", tags=["real-estate"])


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class PropertyRequest(BaseModel):
    address: str = Field(default="123 Main Street, Springfield", description="Property address")
    budget: int = Field(default=450000, description="Budget in USD")
    property_type: str = Field(default="residential")
    credit_score: Optional[int] = Field(default=720)
    dti_ratio: Optional[float] = Field(default=0.32)
    down_payment_pct: Optional[int] = Field(default=20)


class PipelineRequest(PropertyRequest):
    agent_order: Optional[List[str]] = Field(
        default=None,
        description="Ordered list of agent names to execute. Defaults to full pipeline.",
    )


# ---------------------------------------------------------------------------
# Dependency: kernel is injected from app.main via router state
# ---------------------------------------------------------------------------

def _kernel():
    from app.main import kernel
    return kernel


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/status")
async def status():
    kernel = _kernel()
    return kernel.get_status()


@router.post("/scout")
async def scout(req: PropertyRequest):
    kernel = _kernel()
    agent = kernel.get_agent("PropertyScout")
    if not agent:
        raise HTTPException(500, "PropertyScout agent not registered")
    result = agent.execute(req.model_dump())
    return result


@router.post("/valuation")
async def valuation(req: PropertyRequest):
    kernel = _kernel()
    # Run scout first to get listings data
    scout_agent = kernel.get_agent("PropertyScout")
    scout_result = scout_agent.execute(req.model_dump()) if scout_agent else {}

    task = {**req.model_dump(), **scout_result}
    agent = kernel.get_agent("Valuation")
    if not agent:
        raise HTTPException(500, "Valuation agent not registered")
    return agent.execute(task)


@router.post("/risk")
async def risk(req: PropertyRequest):
    kernel = _kernel()
    scout_agent = kernel.get_agent("PropertyScout")
    scout_result = scout_agent.execute(req.model_dump()) if scout_agent else {}

    task = {**req.model_dump(), **scout_result}
    agent = kernel.get_agent("Risk")
    if not agent:
        raise HTTPException(500, "Risk agent not registered")
    return agent.execute(task)


@router.post("/negotiation")
async def negotiation(req: PropertyRequest):
    kernel = _kernel()
    pipeline_result = await kernel.execute_pipeline(
        req.model_dump(),
        agent_order=["PropertyScout", "Valuation", "Negotiation"],
    )
    return pipeline_result.get("Negotiation", {})


@router.post("/mortgage")
async def mortgage(req: PropertyRequest):
    kernel = _kernel()
    pipeline_result = await kernel.execute_pipeline(
        req.model_dump(),
        agent_order=["PropertyScout", "Negotiation", "Mortgage"],
    )
    return pipeline_result.get("Mortgage", {})


@router.post("/legal")
async def legal(req: PropertyRequest):
    kernel = _kernel()
    scout_agent = kernel.get_agent("PropertyScout")
    scout_result = scout_agent.execute(req.model_dump()) if scout_agent else {}

    task = {**req.model_dump(), **scout_result}
    agent = kernel.get_agent("Legal")
    if not agent:
        raise HTTPException(500, "Legal agent not registered")
    return agent.execute(task)


@router.post("/portfolio")
async def portfolio(req: PropertyRequest):
    kernel = _kernel()
    agent = kernel.get_agent("Portfolio")
    if not agent:
        raise HTTPException(500, "Portfolio agent not registered")
    return agent.execute(req.model_dump())


@router.post("/pipeline")
async def pipeline(req: PipelineRequest):
    kernel = _kernel()
    result = await kernel.execute_pipeline(
        req.model_dump(),
        agent_order=req.agent_order,
    )
    return {"pipeline_result": result}
