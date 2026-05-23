"""AgentKernel -- central orchestrator for the MiMo Real Estate agent pipeline."""

from __future__ import annotations

import asyncio
import logging
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class AgentStatus:
    name: str
    registered_at: float
    last_executed: Optional[float] = None
    execution_count: int = 0
    last_error: Optional[str] = None


class AgentKernel:
    """Central kernel that registers agents, manages an event bus, and
    orchestrates pipeline execution across all real-estate agents."""

    def __init__(self) -> None:
        self._agents: Dict[str, Any] = {}
        self._status: Dict[str, AgentStatus] = {}
        self._event_listeners: Dict[str, List[Callable]] = defaultdict(list)
        self._pipeline_results: List[Dict[str, Any]] = []
        self._initialized = False
        logger.info("AgentKernel created")

    # ------------------------------------------------------------------
    # Agent registration
    # ------------------------------------------------------------------

    def register_agent(self, name: str, agent: Any) -> None:
        """Register an agent with the kernel."""
        self._agents[name] = agent
        self._status[name] = AgentStatus(name=name, registered_at=time.time())
        logger.info("Registered agent: %s", name)

    def get_agent(self, name: str) -> Any:
        return self._agents.get(name)

    def list_agents(self) -> List[str]:
        return list(self._agents.keys())

    # ------------------------------------------------------------------
    # Event bus
    # ------------------------------------------------------------------

    def subscribe(self, event: str, callback: Callable) -> None:
        self._event_listeners[event].append(callback)

    def publish(self, event: str, data: Any = None) -> None:
        for cb in self._event_listeners.get(event, []):
            try:
                cb(data)
            except Exception:
                logger.exception("Event handler error for %s", event)

    # ------------------------------------------------------------------
    # Pipeline execution
    # ------------------------------------------------------------------

    async def execute_pipeline(
        self, task: Dict[str, Any], agent_order: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Execute a task through a pipeline of agents.

        Parameters
        ----------
        task : dict
            The task payload forwarded to each agent.
        agent_order : list[str], optional
            Ordered agent names to run. Defaults to registration order.

        Returns
        -------
        dict  Combined results keyed by agent name.
        """
        if agent_order is None:
            agent_order = list(self._agents.keys())

        results: Dict[str, Any] = {}
        accumulated: Dict[str, Any] = dict(task)

        self.publish("pipeline:start", {"agents": agent_order})

        for name in agent_order:
            agent = self._agents.get(name)
            if agent is None:
                logger.warning("Agent %s not found, skipping", name)
                continue

            status = self._status[name]
            try:
                self.publish("agent:start", {"agent": name})
                result = await asyncio.to_thread(agent.execute, accumulated)
                results[name] = result
                accumulated.update(result)
                status.last_executed = time.time()
                status.execution_count += 1
                self.publish("agent:complete", {"agent": name, "result": result})
            except Exception as exc:
                status.last_error = str(exc)
                results[name] = {"error": str(exc)}
                self.publish("agent:error", {"agent": name, "error": str(exc)})

        self.publish("pipeline:complete", {"results": results})
        return results

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def get_status(self) -> Dict[str, Any]:
        return {
            "initialized": self._initialized,
            "registered_agents": len(self._agents),
            "agents": {
                name: {
                    "registered_at": s.registered_at,
                    "last_executed": s.last_executed,
                    "execution_count": s.execution_count,
                    "last_error": s.last_error,
                }
                for name, s in self._status.items()
            },
        }

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def initialize(self) -> None:
        """Mark the kernel as initialized."""
        self._initialized = True
        logger.info("AgentKernel initialized with %d agents", len(self._agents))
