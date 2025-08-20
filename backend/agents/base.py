from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class Offer:
    """Represents an offer made during negotiation."""
    price: int
    note: str = ""  # optional message / pitch


class AgentBase:
    """Base class for a negotiation agent (buyer or seller)."""

    def __init__(self, role: str, persona_name: str):
        assert role in {"buyer", "seller"}, "Role must be either 'buyer' or 'seller'"
        self.role = role
        self.persona_name = persona_name

    # ---- Persona Style (override in subclasses) ----
    def style(self, text: str) -> str:
        """Wrap text in persona-specific tone (e.g., aggressive, diplomatic)."""
        return text

    # ---- Negotiation Actions (must be overridden) ----
    def opening_offer(self, context: Dict[str, Any]) -> Offer:
        """Return the first move to start the negotiation."""
        raise NotImplementedError

    def counter_offer(self, context: Dict[str, Any], last_opponent_offer: Offer) -> Offer:
        """Return the counter offer after seeing opponent's last move."""
        raise NotImplementedError

    def should_accept(self, context: Dict[str, Any], opponent_offer: Offer) -> bool:
        """Decide whether to accept opponent's offer."""
        raise NotImplementedError

    # ---- Character Consistency (scoring) ----
    def character_score_snippet(self, message: str) -> float:
        """
        Return a score (0..1) measuring how much this message fits the persona style.
        Override in each persona.
        """
        return 1.0  # neutral by default


# Utility function to keep price within limits
def clip_price(x: int, lo: int, hi: int) -> int:
    """Clamp price between lower (lo) and upper (hi) bounds."""
    return max(lo, min(hi, x))
