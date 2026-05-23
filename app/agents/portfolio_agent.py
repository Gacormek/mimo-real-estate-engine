"""Portfolio Agent -- holdings overview, cash flow analysis, ROI calculation."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class PortfolioAgent:
    """Analyzes a real estate portfolio for holdings, cash flow, and ROI."""

    def __init__(self, kernel: Any) -> None:
        self.kernel = kernel
        self.name = "Portfolio"
        logger.info("PortfolioAgent initialized")

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        holdings = self._current_holdings(task)
        cash_flow = self._cash_flow_analysis(holdings)
        roi = self._roi_calculation(holdings, cash_flow)

        return {
            "portfolio": {
                "holdings": holdings,
                "cash_flow": cash_flow,
                "roi": roi,
            }
        }

    def _current_holdings(self, task: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "property_id": "H-001",
                "address": "789 Cedar Lane, Springfield",
                "purchase_price": 380000,
                "current_value": 425000,
                "purchase_date": "2020-06-15",
                "mortgage_balance": 280000,
                "monthly_rent": 2200,
                "occupancy": True,
            },
            {
                "property_id": "H-002",
                "address": "321 Birch Court, Springfield",
                "purchase_price": 290000,
                "current_value": 335000,
                "purchase_date": "2021-11-01",
                "mortgage_balance": 230000,
                "monthly_rent": 1800,
                "occupancy": True,
            },
        ]

    def _cash_flow_analysis(self, holdings: List[Dict[str, Any]]) -> Dict[str, Any]:
        total_rent = sum(h["monthly_rent"] for h in holdings)
        total_expenses = 0
        for h in holdings:
            mortgage_payment = h["mortgage_balance"] * 0.005
            total_expenses += mortgage_payment + h["monthly_rent"] * 0.30

        monthly_cf = total_rent - total_expenses
        annual_cf = monthly_cf * 12

        return {
            "total_monthly_rent": total_rent,
            "total_monthly_expenses": round(total_expenses, 2),
            "monthly_cash_flow": round(monthly_cf, 2),
            "annual_cash_flow": round(annual_cf, 2),
            "vacancy_reserve_pct": 5,
        }

    def _roi_calculation(
        self, holdings: List[Dict[str, Any]], cash_flow: Dict[str, Any]
    ) -> Dict[str, Any]:
        total_invested = sum(
            h["purchase_price"] - h["mortgage_balance"] for h in holdings
        )
        total_equity = sum(
            h["current_value"] - h["mortgage_balance"] for h in holdings
        )
        annual_cf = cash_flow["annual_cash_flow"]
        appreciation = sum(
            h["current_value"] - h["purchase_price"] for h in holdings
        )

        cash_on_cash = round((annual_cf / total_invested) * 100, 2) if total_invested else 0
        total_roi = round(((annual_cf + appreciation) / total_invested) * 100, 2) if total_invested else 0

        return {
            "total_equity": total_equity,
            "total_invested": total_invested,
            "cash_on_cash_roi_pct": cash_on_cash,
            "total_roi_pct": total_roi,
            "appreciation_gain": appreciation,
            "cap_rate_pct": round(
                (annual_cf / sum(h["current_value"] for h in holdings)) * 100, 2
            ),
        }
