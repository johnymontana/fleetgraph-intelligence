"""FastAPI backend: proxies chat messages to Neo4j Aura Agent."""

import os
import time

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

app = FastAPI(title="FleetGraph Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Aura Agent config
AGENT_ENDPOINT = os.environ.get("AURA_AGENT_ENDPOINT", "")
CLIENT_ID = os.environ.get("AURA_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("AURA_CLIENT_SECRET", "")
TOKEN_URL = "https://api.neo4j.io/oauth/token"

_token_cache = {"token": None, "expires": 0}


def _get_token():
    if _token_cache["token"] and time.time() < _token_cache["expires"]:
        return _token_cache["token"]

    resp = httpx.post(
        TOKEN_URL,
        auth=(CLIENT_ID, CLIENT_SECRET),
        data={"grant_type": "client_credentials"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    data = resp.json()
    _token_cache["token"] = data["access_token"]
    _token_cache["expires"] = time.time() + data.get("expires_in", 3600) - 300
    return _token_cache["token"]


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    cypher: str | None = None


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not AGENT_ENDPOINT:
        raise HTTPException(500, "AURA_AGENT_ENDPOINT not configured")

    try:
        token = _get_token()
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                AGENT_ENDPOINT,
                json={"input": req.message},
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                timeout=60.0,
            )
        resp.raise_for_status()
        data = resp.json()

        response_text = data.get("output", data.get("message", str(data)))
        cypher = data.get("cypher", data.get("query"))

        return ChatResponse(response=response_text, cypher=cypher)
    except httpx.HTTPStatusError as e:
        raise HTTPException(e.response.status_code, str(e))
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/api/health")
async def health():
    return {"status": "ok"}
