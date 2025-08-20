# This script creates a complete starter project scaffold for an "AI Negotiator Showdown" app.
# It includes:
# - A FastAPI backend with a pluggable negotiation engine and sample personas
# - A simple frontend (HTML + JS) to run negotiations and visualize transcripts
# - A placeholder LLM client for integrating the provided Llama-3-8B API
# - A README with setup instructions
#
# The script writes files to /mnt/data/ai-negotiator-showdown, then zips the folder.

import os, textwrap, json, zipfile, pathlib

root = pathlib.Path("/mnt/data/ai-negotiator-showdown")
backend = root / "backend"
agents = backend / "agents"
frontend = root / "frontend"
root.mkdir(parents=True, exist_ok=True)
backend.mkdir(parents=True, exist_ok=True)
agents.mkdir(parents=True, exist_ok=True)
frontend.mkdir(parents=True, exist_ok=True)

# ---------------- README ----------------
readme = f"""
# AI Negotiator Showdown — Starter Kit (FastAPI + Vanilla JS)

This starter kit helps you build and demo a negotiation agent with a defined **persona**, **tactics**, and **scoring**.
It's designed for beginners but flexible enough to extend for competitions.

## Features
- **FastAPI backend**: negotiation loop, persona-driven strategies, scoring.
- **Personas included**: AggressiveTrader, SmoothDiplomat, DataDrivenAnalyst.
- **LLM integration point**: plug in the provided **Llama-3-8B API** in `llama_client.py` (one function).
- **Simple web UI**: pick buyer/seller personas, item details, bounds, run the round, view transcript + score.
- **3-minute cap** (configurable) and **max rounds** safeguard.
- **Deterministic tactics** work even without the LLM (great for offline testing).

## Quick Start
1. **Python env**
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
