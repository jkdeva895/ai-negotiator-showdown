from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from engine import run_negotiation, NegotiationRequest, PERSONA_MAP

app = FastAPI()

# ✅ Allow frontend (http://127.0.0.1:8080) to call backend (http://127.0.0.1:8800)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # in dev we allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "AI Negotiator Backend is running 🚀"}

@app.get("/agents")
def get_agents():
    return {"personas": list(PERSONA_MAP.keys())}

@app.post("/negotiate")
def negotiate(payload: NegotiationRequest):
    return run_negotiation(payload)
