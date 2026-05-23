"""Mortgage Agent -- rate comparison, approval probability, payment calculation."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class MortgageAgent:
    """Compares mortgage products, estimates approval probability, and
    calculates payment schedules."""

    def __init__(self, kernel: Any) -> None:
        self.kernel = kernel
        self.name = "Mortgage"
        logger.info("MortgageAgent initialized")

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        listings = task.get("listings", [])
        negotiation = task.get("negotiation", {})

        price = 450000
        if negotiation:
            strategy = negotiation.get("offer_strategy", {})
            price = strategy.get("recommended_offer", price)
        elif listings:
            price = listings[0].get("price", price)

        down_payment_pct = task.get("down_payment_pct", 20)
        loan_amount = int(price * (1 - down_payment_pct / 100))

        rates = self._rate_comparison(loan_amount)
        approval = self._approval_probability(task)
        payments = self._payment_schedule(loan_amount, rates[0]["rate"], 30)

        return {
            "mortgage": {
                "loan_amount": loan_amount,
                "rate_comparison": rates,
                "approval_probability": approval,
                "payment_schedule": payments,
            }
        }

    def _rate_comparison(self, loan_amount: int) -> List[Dict[str, Any]]:
        return [
            {"lender": "National Bank", "rate": 6.25, "apr": 6.38, "type": "30yr_fixed", "closing_costs": 4500},
            {"lender": "Credit Union", "rate": 6.10, "apr": 6.22, "type": "30yr_fixed", "closing_costs": 3800},
            {"lender": "Online Lender", "rate": 6.45, "apr": 6.55, "type": "30yr_fixed", "closing_costs": 3200},
            {"lender": "National Bank", "rate": 5.65, "apr": 5.80, "type": "15yr_fixed", "closing_costs": 4200},
        ]

    def _approval_probability(self, task: Dict[str, Any]) -> Dict[str, Any]:
        credit_score = task.get("credit_score", 720)
        dti = task.get("dti_ratio", 0.32)

        probability = 0.90
        if credit_score < 680:
            probability = 0.60
        elif credit_score < 720:
            probability = 0.80
        if dti > 0.43:
            probability -= 0.15

        return {
            "probability": round(min(max(probability, 0.0), 1.0), 2),
            "credit_score": credit_score,
            "dti_ratio": dti,
            "factors": [
                "stable employment history",
                "sufficient reserves",
                "acceptable debt-to-income ratio",
            ],
        }

    def _payment_schedule(
        self, loan_amount: int, annual_rate: float, term_years: int
    ) -> Dict[str, Any]:
        monthly_rate = annual_rate / 100 / 12
        num_payments = term_years * 12
        if monthly_rate == 0:
            monthly = loan_amount / num_payments
        else:
            monthly = (
                loan_amount
                * (monthly_rate * (1 + monthly_rate) ** num_payments)
                / ((1 + monthly_rate) ** num_payments - 1)
            )
        total_paid = monthly * num_payments
        total_interest = total_paid - loan_amount

        return {
            "monthly_payment": round(monthly, 2),
            "total_paid": round(total_paid, 2),
            "total_interest": round(total_interest, 2),
            "term_years": term_years,
            "annual_rate": annual_rate,
        }
