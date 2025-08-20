import time
from typing import Dict, Any, List
from pydantic import BaseModel
from agents.base import Offer, AgentBase
from agents.personas import AggressiveTrader, SmoothDiplomat, DataDrivenAnalyst
from settings import (
    DEFAULT_TIME_LIMIT_SEC,
    MAX_ROUNDS,
    WEIGHT_PROFIT_SAVINGS,
    WEIGHT_CHARACTER,
    WEIGHT_SPEED,
)

# Map persona names to classes
PERSONA_MAP = {
    "AggressiveTrader": AggressiveTrader,
    "SmoothDiplomat": SmoothDiplomat,
    "DataDrivenAnalyst": DataDrivenAnalyst,
}

# Input schema for negotiations
class NegotiationRequest(BaseModel):
    item: str = "100 Boxes of Grade-A Alphonso Mangoes"
    buyer_persona: str
    seller_persona: str
    buyer_max: int
    seller_min: int
    time_limit_sec: int = DEFAULT_TIME_LIMIT_SEC
    max_rounds: int = MAX_ROUNDS

# Output schema for results
class NegotiationResult(BaseModel):
    transcript: List[Dict[str, Any]]
    deal_price: int | None
    role_wins: str | None  # buyer / seller / none
    scores: Dict[str, float]
    elapsed_sec: float


# Build agent by persona
def build_agent(role: str, persona: str) -> AgentBase:
    cls = PERSONA_MAP.get(persona)
    if not cls:
        raise ValueError(f"Unknown persona: {persona}")
    return cls(role=role, persona_name=persona)


# Compute scoring after a match
def compute_scores(result: NegotiationResult, buyer_max: int, seller_min: int) -> Dict[str, float]:
    # Profit/Savings component
    if result.deal_price is None:
        profit_savings_buyer = profit_savings_seller = 0.0
    else:
        savings = max(0, buyer_max - result.deal_price)
        profit = max(0, result.deal_price - seller_min)
        span = max(1, buyer_max - seller_min)  # avoid division by zero
        profit_savings_buyer = savings / span
        profit_savings_seller = profit / span

    # Character score (average across turns)
    buyer_char, seller_char = 0.0, 0.0
    nb_b, nb_s = 0, 0
    for turn in result.transcript:
        if turn["role"] == "buyer":
            buyer_char += turn.get("char_score", 0.0)
            nb_b += 1
        elif turn["role"] == "seller":
            seller_char += turn.get("char_score", 0.0)
            nb_s += 1
    buyer_char = (buyer_char / nb_b) if nb_b else 0.0
    seller_char = (seller_char / nb_s) if nb_s else 0.0

    # Speed bonus (faster deal = higher score)
    if result.elapsed_sec <= 0:
        speed_bonus = 0.0
    else:
        speed_bonus = max(0.0, 1.0 - (result.elapsed_sec / DEFAULT_TIME_LIMIT_SEC))

    # Final weighted scores
    buyer_total = (
        WEIGHT_PROFIT_SAVINGS * profit_savings_buyer
        + WEIGHT_CHARACTER * buyer_char
        + WEIGHT_SPEED * speed_bonus
    )
    seller_total = (
        WEIGHT_PROFIT_SAVINGS * profit_savings_seller
        + WEIGHT_CHARACTER * seller_char
        + WEIGHT_SPEED * speed_bonus
    )

    return {
        "buyer_total": round(buyer_total, 3),
        "seller_total": round(seller_total, 3),
        "profit_savings_buyer": round(profit_savings_buyer, 3),
        "profit_savings_seller": round(profit_savings_seller, 3),
        "buyer_character": round(buyer_char, 3),
        "seller_character": round(seller_char, 3),
        "speed_bonus": round(speed_bonus, 3),
    }


# Main negotiation loop
def run_negotiation(payload: NegotiationRequest) -> NegotiationResult:
    start = time.time()
    ctx = {
        "item": payload.item,
        "buyer_max": payload.buyer_max,
        "seller_min": payload.seller_min,
    }

    buyer = build_agent("buyer", payload.buyer_persona)
    seller = build_agent("seller", payload.seller_persona)

    transcript: List[Dict[str, Any]] = []

    # Opening offers
    b_offer = buyer.opening_offer(ctx)
    s_offer = seller.opening_offer(ctx)

    transcript.append({
        "role": "buyer",
        "price": b_offer.price,
        "note": b_offer.note,
        "char_score": buyer.character_score_snippet(b_offer.note),
    })
    transcript.append({
        "role": "seller",
        "price": s_offer.price,
        "note": s_offer.note,
        "char_score": seller.character_score_snippet(s_offer.note),
    })

    deal_price = None
    last_b, last_s = b_offer, s_offer
    rounds = 1

    def within_time():
        return (time.time() - start) < payload.time_limit_sec

    # Negotiation loop
    while rounds < payload.max_rounds and within_time():
        # Buyer checks seller’s last offer
        if buyer.should_accept(ctx, last_s) and last_s.price <= payload.buyer_max:
            deal_price = last_s.price
            transcript.append({"role": "system", "event": "buyer_accepted", "price": deal_price})
            break

        # Seller checks buyer’s last offer
        if seller.should_accept(ctx, last_b) and last_b.price >= payload.seller_min:
            deal_price = last_b.price
            transcript.append({"role": "system", "event": "seller_accepted", "price": deal_price})
            break

        # Counter offers
        next_b = buyer.counter_offer(ctx, last_s)
        next_s = seller.counter_offer(ctx, last_b)

        transcript.append({
            "role": "buyer",
            "price": next_b.price,
            "note": next_b.note,
            "char_score": buyer.character_score_snippet(next_b.note),
        })
        transcript.append({
            "role": "seller",
            "price": next_s.price,
            "note": next_s.note,
            "char_score": seller.character_score_snippet(next_s.note),
        })

        last_b, last_s = next_b, next_s
        rounds += 1

    elapsed = time.time() - start

    # Decide winner
    role_wins = None
    if deal_price is not None:
        mid = (payload.buyer_max + payload.seller_min) / 2
        role_wins = "buyer" if deal_price < mid else "seller"
    else:
        transcript.append({
            "role": "system",
            "event": "no_deal",
            "reason": "time_or_rounds",
        })

    # Prepare result
    temp_result = NegotiationResult(
        transcript=transcript,
        deal_price=deal_price,
        role_wins=role_wins,
        scores={},
        elapsed_sec=elapsed,
    )

    scores = compute_scores(temp_result, payload.buyer_max, payload.seller_min)
    temp_result.scores = scores

    return temp_result
