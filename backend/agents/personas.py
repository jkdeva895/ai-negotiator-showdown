from __future__ import annotations
from typing import Dict, Any
from .base import AgentBase, Offer, clip_price


# ---------------- Persona 1: Aggressive Trader ---------------
class AggressiveTrader(AgentBase):
    def style(self, text: str) -> str:
        return f"Listen up. {text} Take it or leave it."

    def opening_offer(self, context: Dict[str, Any]) -> Offer:
        if self.role == "seller":
            # Start high (anchor at +25% above min price)
            target = int(context["seller_min"] * 1.25)
            return Offer(price=target, note=self.style("Top quality. Clock's ticking."))
        else:  # buyer
            # Start low (anchor at -25% below max budget)
            target = int(context["buyer_max"] * 0.75)
            return Offer(price=target, note=self.style("Wholesalers won’t pay more."))

    def counter_offer(self, context: Dict[str, Any], last: Offer) -> Offer:
        if self.role == "seller":
            step = max(1, int(0.05 * last.price))  # concede small steps
            offer = max(context["seller_min"], last.price - step)
            return Offer(price=offer, note=self.style("Final stretch."))
        else:  # buyer
            step = max(1, int(0.05 * last.price))
            offer = min(context["buyer_max"], last.price + step)
            return Offer(price=offer, note=self.style("Not a rupee more."))

    def should_accept(self, context: Dict[str, Any], opp: Offer) -> bool:
        if self.role == "seller":
            return opp.price >= context["seller_min"]
        else:
            return opp.price <= context["buyer_max"]

    def character_score_snippet(self, message: str) -> float:
        score = 0.6
        for kw in ["take it or leave it", "final", "clock"]:
            if kw in message.lower():
                score += 0.1
        return min(score, 1.0)


# ---------------- Persona 2: Smooth Diplomat ----------------
class SmoothDiplomat(AgentBase):
    def style(self, text: str) -> str:
        return f"Let's find a win-win. {text} I value long-term partnership."

    def opening_offer(self, context: Dict[str, Any]) -> Offer:
        if self.role == "seller":
            target = int(context["seller_min"] * 1.15)
            return Offer(price=target, note=self.style("Happy to sweeten with quality assurance."))
        else:  # buyer
            target = int(context["buyer_max"] * 0.85)
            return Offer(price=target, note=self.style("Open to bundles or flexible logistics."))

    def counter_offer(self, context: Dict[str, Any], last: Offer) -> Offer:
        midpoint = (context["seller_min"] + context["buyer_max"]) // 2
        if self.role == "seller":
            offer = max(context["seller_min"], midpoint)
            return Offer(price=offer, note=self.style("Shared value matters."))
        else:
            offer = min(context["buyer_max"], midpoint)
            return Offer(price=offer, note=self.style("We can both win."))

    def should_accept(self, context: Dict[str, Any], opp: Offer) -> bool:
        midpoint = (context["seller_min"] + context["buyer_max"]) / 2
        if self.role == "seller":
            return opp.price >= max(context["seller_min"], int(0.95 * midpoint))
        else:
            return opp.price <= min(context["buyer_max"], int(1.05 * midpoint))

    def character_score_snippet(self, message: str) -> float:
        score = 0.6
        for kw in ["win-win", "partnership", "together", "open"]:
            if kw in message.lower():
                score += 0.1
        return min(score, 1.0)


# ---------------- Persona 3: Data-Driven Analyst ----------------
class DataDrivenAnalyst(AgentBase):
    def style(self, text: str) -> str:
        return f"Data says: {text} (source: market trend)"

    def opening_offer(self, context: Dict[str, Any]) -> Offer:
        midpoint = (context["seller_min"] + context["buyer_max"]) // 2
        if self.role == "seller":
            return Offer(price=int(midpoint * 1.1), note=self.style("Grade & origin justify premium."))
        else:  # buyer
            return Offer(price=int(midpoint * 0.9), note=self.style("Seasonal supply is high."))

    def counter_offer(self, context: Dict[str, Any], last: Offer) -> Offer:
        if self.role == "seller":
            target = max(context["seller_min"], int(0.9 * last.price))
        else:
            target = min(context["buyer_max"], int(1.1 * last.price))
        return Offer(price=target, note=self.style("Updating forecast."))

    def should_accept(self, context: Dict[str, Any], opp: Offer) -> bool:
        if self.role == "seller":
            return opp.price >= int(0.98 * context["seller_min"])  # allow small dip
        else:
            return opp.price <= int(1.02 * context["buyer_max"])  # allow small exceed

    def character_score_snippet(self, message: str) -> float:
        score = 0.6
        for kw in ["data", "trend", "forecast", "seasonal", "grade", "origin"]:
            if kw in message.lower():
                score += 0.07
        return min(score, 1.0)
