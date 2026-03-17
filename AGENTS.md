# MCP Streamable (Python) – Agent Guide

## Architecture

This is a Streamable HTTP MCP server built with FastMCP and Starlette. MCP communication uses POST requests with JSON responses; the app is wrapped in ASGI middleware for TOON support.

## TOON Middleware

**Location:** `app/middleware/`

The TOON (Token-Oriented Object Notation) feature is implemented as ASGI middleware in `app/middleware/toon.py` that wraps the MCP streamable HTTP app.

### Architectural Decisions

1. **ASGI response buffering**  
   The middleware replaces the `send` callback with a wrapper that buffers `http.response.start` and `http.response.body` messages. After the inner app completes, we inspect the buffered response. If it is JSON and TOON is requested, we convert and re-send with `Content-Type: application/toon`.

2. **Client opt-in via Accept header**  
   TOON is only used when the client sends `Accept: application/toon`. The MCP transport still requires `application/json` and `text/event-stream`; `application/toon` signals a preference for TOON when the server supports it.

3. **Feature flag**  
   `ENABLE_TOON` or `MCP_ENABLE_TOON` must be set to `1` or `true`. Both server flag and client `Accept` header must be present for TOON responses.

4. **Content-Length exclusion**  
   When converting to TOON, we omit `Content-Length` from the new headers. The TOON body may differ in size from the original JSON; omitting `Content-Length` avoids mismatches and lets the ASGI server handle framing.

### Usage

- **Default:** JSON responses (no changes for existing clients).
- **TOON:** Set `ENABLE_TOON=1` and send `Accept: application/json, text/event-stream, application/toon`.
