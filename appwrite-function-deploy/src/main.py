"""Appwrite Functions entrypoint for the existing FastAPI application."""

import httpx
from aiohttp import web

from app.main import app


async def main(context):
    """Forward Appwrite's HTTP-domain request to the FastAPI ASGI app."""
    incoming = context.req.raw
    body = await incoming.read()
    headers = {
        name: value
        for name, value in incoming.headers.items()
        if name.lower() not in {"host", "content-length", "connection", "transfer-encoding"}
    }
    url = "http://appwrite-function" + str(incoming.rel_url)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://appwrite-function") as client:
        response = await client.request(
            method=incoming.method,
            url=url,
            headers=headers,
            content=body,
        )

    response_headers = {
        name: value
        for name, value in response.headers.items()
        if name.lower() not in {"content-length", "content-encoding", "transfer-encoding", "connection"}
    }
    return web.Response(
        status=response.status_code,
        body=response.content,
        headers=response_headers,
    )
