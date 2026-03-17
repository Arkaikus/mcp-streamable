"""ASGI middleware that converts JSON responses to TOON when requested."""

import json
import os

from toon_format import encode as toon_encode


def is_toon_enabled() -> bool:
    """Return True when ENABLE_TOON or MCP_ENABLE_TOON is set to '1' or 'true'."""
    return (
        os.environ.get("ENABLE_TOON", "").lower() in ("1", "true")
        or os.environ.get("MCP_ENABLE_TOON", "").lower() in ("1", "true")
    )


class ToonMiddleware:
    """ASGI middleware that converts JSON responses to TOON when requested."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        if not is_toon_enabled():
            await self.app(scope, receive, send)
            return

        accept = next(
            (v.decode() for k, v in scope.get("headers", []) if k == b"accept"),
            "",
        )
        if "application/toon" not in accept:
            await self.app(scope, receive, send)
            return

        status = None
        headers = []
        body_chunks = []

        async def send_wrapper(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                headers[:] = list(message.get("headers", []))
            elif message["type"] == "http.response.body":
                body_chunks.append(message.get("body", b""))

        await self.app(scope, receive, send_wrapper)

        body = b"".join(body_chunks)
        content_type = next(
            (v.decode() for k, v in headers if k.lower() == b"content-type"),
            "",
        )

        if "application/json" in content_type:
            try:
                data = json.loads(body)
                toon_body = toon_encode(data).encode("utf-8")
                new_headers = [
                    (k, v)
                    for k, v in headers
                    if k.lower() not in (b"content-type", b"content-length")
                ]
                new_headers.append((b"content-type", b"application/toon"))
                await send(
                    {
                        "type": "http.response.start",
                        "status": status,
                        "headers": new_headers,
                    }
                )
                await send({"type": "http.response.body", "body": toon_body})
                return
            except (json.JSONDecodeError, TypeError):
                pass

        await send(
            {"type": "http.response.start", "status": status, "headers": headers}
        )
        await send({"type": "http.response.body", "body": body})
