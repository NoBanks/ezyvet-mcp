"""ezyVet REST API client with OAuth 2.0 Client Credentials auth."""

import os
import time
from typing import Any

import httpx


class EzyVetAPIError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"ezyVet API error {status_code}: {message}")


class EzyVetClient:
    """Async client for ezyVet REST API v1 with OAuth 2.0 token auto-renewal."""

    def __init__(self):
        partner_id = os.environ.get("EZYVET_PARTNER_ID")
        client_id = os.environ.get("EZYVET_CLIENT_ID")
        client_secret = os.environ.get("EZYVET_CLIENT_SECRET")
        if not (partner_id and client_id and client_secret):
            raise ValueError(
                "EZYVET_PARTNER_ID, EZYVET_CLIENT_ID, and EZYVET_CLIENT_SECRET environment variables are all required"
            )
        base_url = os.environ.get("EZYVET_API_BASE", "https://api.trial.ezyvet.com/v1")

        self._partner_id = partner_id
        self._client_id = client_id
        self._client_secret = client_secret
        self._base_url = base_url.rstrip("/")
        self._token: str | None = None
        self._token_expires_at: float = 0
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(60.0, connect=10.0),
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def _get_token(self) -> str:
        if self._token and time.time() < self._token_expires_at - 30:
            return self._token
        response = await self._client.post(
            "/oauth/access_token",
            data={
                "partner_id": self._partner_id,
                "client_id": self._client_id,
                "client_secret": self._client_secret,
                "grant_type": "client_credentials",
            },
        )
        if response.status_code >= 400:
            raise EzyVetAPIError(status_code=response.status_code, message=f"oauth failure: {response.text}")
        data = response.json()
        self._token = data.get("access_token", "")
        expires_in = data.get("expires_in", 900)
        self._token_expires_at = time.time() + expires_in
        return self._token

    def _handle(self, response: httpx.Response) -> Any:
        if response.status_code >= 400:
            try:
                body = response.json()
                message = body.get("messages") or body.get("message") or str(body)
            except Exception:
                message = response.text or "unknown error"
            raise EzyVetAPIError(status_code=response.status_code, message=str(message))
        return response.json() if response.content else {}

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        token = await self._get_token()
        response = await self._client.get(path, params=params, headers={"Authorization": f"Bearer {token}"})
        return self._handle(response)

    async def _post(self, path: str, body: dict[str, Any]) -> Any:
        token = await self._get_token()
        response = await self._client.post(path, json=body, headers={"Authorization": f"Bearer {token}"})
        return self._handle(response)

    async def list_animals(self, limit: int = 50) -> Any:
        return await self._get("/animal", params={"limit": limit})

    async def get_animal(self, animal_id: int) -> Any:
        return await self._get(f"/animal/{animal_id}")

    async def list_contacts(self, limit: int = 50) -> Any:
        return await self._get("/contact", params={"limit": limit})

    async def list_appointments(self, from_date: str | None = None, to_date: str | None = None, limit: int = 50) -> Any:
        params: dict[str, Any] = {"limit": limit}
        if from_date:
            params["from_date"] = from_date
        if to_date:
            params["to_date"] = to_date
        return await self._get("/appointment", params=params)

    async def create_appointment(self, animal_id: int, contact_id: int, appointment_type_id: int, start_at: str, end_at: str | None = None) -> Any:
        body: dict[str, Any] = {
            "animal_id": animal_id,
            "contact_id": contact_id,
            "appointment_type_id": appointment_type_id,
            "start_at": start_at,
        }
        if end_at:
            body["end_at"] = end_at
        return await self._post("/appointment", body)

    async def list_consults(self, limit: int = 50) -> Any:
        return await self._get("/consult", params={"limit": limit})

    async def list_invoices(self, limit: int = 50) -> Any:
        return await self._get("/invoice", params={"limit": limit})

    async def list_products(self, limit: int = 50) -> Any:
        return await self._get("/product", params={"limit": limit})
