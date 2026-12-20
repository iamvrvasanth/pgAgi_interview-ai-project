"""Appwrite TablesDB persistence for serverless interview sessions."""

import json
import os
from urllib.parse import quote

import httpx
from fastapi import HTTPException, Request
from fastapi.encoders import jsonable_encoder


class AppwriteSessionStore:
    def __init__(self, endpoint: str, project_id: str, api_key: str, database_id: str, table_id: str):
        self.endpoint = endpoint.rstrip("/")
        self.database_id = database_id
        self.table_id = table_id
        self.headers = {
            "X-Appwrite-Project": project_id,
            "X-Appwrite-Key": api_key,
            "Content-Type": "application/json",
        }

    @classmethod
    def from_request(cls, request: Request):
        # Local development keeps its existing in-process session behavior.
        in_function = bool(os.getenv("APPWRITE_FUNCTION_PROJECT_ID"))
        if not in_function:
            return None

        project_id = os.getenv("APPWRITE_FUNCTION_PROJECT_ID")
        endpoint = os.getenv("APPWRITE_FUNCTION_API_ENDPOINT", "https://sgp.cloud.appwrite.io/v1")
        database_id = os.getenv("APPWRITE_DATABASE_ID")
        table_id = os.getenv("APPWRITE_SESSIONS_TABLE_ID")
        api_key = request.headers.get("x-appwrite-key")
        if not all((project_id, database_id, table_id, api_key)):
            raise HTTPException(
                status_code=503,
                detail="Appwrite session storage is not configured. Set the database and table IDs and enable the function rows.read and rows.write scopes.",
            )
        return cls(endpoint, project_id, api_key, database_id, table_id)

    @staticmethod
    def session_id_from_path(path: str):
        parts = [part for part in path.strip("/").split("/") if part]
        try:
            index = parts.index("interview")
        except ValueError:
            return None
        if len(parts) > index + 1 and parts[index + 1] not in {"start"}:
            return parts[index + 1]
        return None

    def _row_url(self, session_id: str | None = None):
        base = f"{self.endpoint}/tablesdb/{quote(self.database_id, safe='')}/tables/{quote(self.table_id, safe='')}/rows"
        return f"{base}/{quote(session_id, safe='')}" if session_id else base

    def load(self, session_id: str):
        response = httpx.get(self._row_url(session_id), headers=self.headers, timeout=15)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        payload = response.json().get("payload")
        return json.loads(payload) if payload else None

    def save(self, session: dict):
        session_id = session["session_id"]
        data = {"payload": json.dumps(jsonable_encoder(session), ensure_ascii=False)}
        response = httpx.put(
            self._row_url(session_id),
            headers=self.headers,
            json={"data": data},
            timeout=15,
        )
        if response.status_code == 404:
            response = httpx.post(
                self._row_url(),
                headers=self.headers,
                json={"rowId": session_id, "data": data, "permissions": []},
                timeout=15,
            )
        response.raise_for_status()
