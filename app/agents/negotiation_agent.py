"""Negotiation Agent -- offer strategy and counter-offer recommendations."""

from __future__ import annotations

import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


class NegotiationAgent:
    """Generates data-driven offer strategies and counter-offer guidance."""

    def __init__(self, kernel: Any) -> None:
        self.kernel = kernel
        self.name = "Negotiation"
        logger.info("NegotiationAgent initialized")

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        listings = task.get("listings", [])
        valuation = task.get("valuation", {})
        risk = task.get("risk", {})

        listing_price = 450000
        if listings:
            listing_price = listings[0].get("price", listing_price)

        estimated_value = valuation.get("estimated_value", listing_price)
        days_on_market = listings[0].get("days_on_market", 14) if listings else 14

        strategy = self._offer_strategy(listing_price, estimated_value, days_on_market)
        counter = self._counter_offer_guidance(listing_price, estimated_value)

        return {
            "negotiation": {
                "offer_strategy": strategy,
                "counter_offer_guidance": counter,
            }
        }

    def _offer_strategy(
        self, listing_price: int, estimated_value: int, days_on_market: int
    ) -> Dict[str, Any]:
        discount_pct = 0.03
        if days_on_market > 30:
            discount_pct = 0.06
        elif days_on_market > 60:
            discount_pct = 0.10

        initial_offer = int(estimated_value * (1 - discount_pct))

        return {
            "recommended_offer": initial_offer,
            "listing_price": listing_price,
            "discount_from_listing_pct": round(
                (1 - initial_offer / listing_price) * 100, 1
            ),
            "rationale": (
                f"Property listed {days_on_market} days. "
                f"Estimated value is ${estimated_value:,}. "
                f"Recommended opening offer is {discount_pct*100:.0f}% below estimated value."
            ),
            "escalation_budget": int(estimated_value * 0.98),
            "contingencies": ["inspection", "financing", "appraisal"],
        }

    def _counter_offer_guidance(
        self, listing_price: int, estimated_value: int
    ) -> Dict[str, Any]:
        return {
            "max_recommended_price": int(estimated_value * 1.02),
            "walk_away_price": int(listing_price * 1.03),
            "common_concessions": [
                "seller covers closing costs",
                "repair credit after inspection",
                "extended closing timeline",
            ],
        }
