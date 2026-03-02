"""Client for the Neo4j Aura Agent REST API."""

import os
import time

import httpx
from dotenv import load_dotenv

load_dotenv()


class AuraAgentClient:
    TOKEN_URL = "https://api.neo4j.io/oauth/token"

    def __init__(self):
        self.endpoint = os.environ["AURA_AGENT_ENDPOINT"]
        self.client_id = os.environ["AURA_CLIENT_ID"]
        self.client_secret = os.environ["AURA_CLIENT_SECRET"]
        self._token = None
        self._token_expires = 0

    def _get_token(self):
        """Fetch or return cached OAuth2 bearer token."""
        if self._token and time.time() < self._token_expires:
            return self._token

        response = httpx.post(
            self.TOKEN_URL,
            auth=(self.client_id, self.client_secret),
            data={"grant_type": "client_credentials"},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        response.raise_for_status()
        data = response.json()
        self._token = data["access_token"]
        # Expire 5 minutes early to be safe
        self._token_expires = time.time() + data.get("expires_in", 3600) - 300
        return self._token

    def query(self, input_text):
        """Send a question to the Aura Agent and return the response text."""
        token = self._get_token()
        response = httpx.post(
            self.endpoint,
            json={"input": input_text},
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=60.0,
        )
        response.raise_for_status()
        data = response.json()
        # Aura Agent returns a message structure — extract the text
        if isinstance(data, dict):
            return data.get("output", data.get("message", str(data)))
        return str(data)
