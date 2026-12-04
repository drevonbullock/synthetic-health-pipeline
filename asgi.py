"""ASGI entrypoint so the Streamlit dashboard can run on Vercel (or any ASGI server).

Local:  .venv/bin/uvicorn asgi:app --port 8501
Vercel: picks up `app` from this file (see pyproject.toml).

Streamlit sets the page title in the browser after it loads, so link
previews (LinkedIn, iMessage, Slack) would only ever see "Streamlit".
MetaTags rewrites the first HTML page so crawlers get a real title,
description and preview image.
"""
import os

import streamlit as st

SITE_URL = os.environ.get("SITE_URL", "https://synthetic-health-pipeline.vercel.app")
TITLE = "Synthetic Health Pipeline · Drevon Bullock"
DESCRIPTION = (
    "Real-sounding doctor visits, made by AI, so other AI can learn from them. "
    "Browse 84 sample conversations in 2 languages."
)

HEAD_TAGS = f"""
<meta name="description" content="{DESCRIPTION}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:image" content="{SITE_URL}/app/static/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{TITLE}">
<meta name="twitter:description" content="{DESCRIPTION}">
<meta name="twitter:image" content="{SITE_URL}/app/static/og.png">
<meta name="theme-color" content="#0e1219">
""".encode()


class MetaTags:
    """Inject meta tags into the HTML shell served at "/". Everything else
    (WebSocket, static files, lifespan) passes straight through."""

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("path") not in ("/", "/index.html"):
            return await self.inner(scope, receive, send)

        # Ask for an uncompressed body so it can be edited.
        headers = [(k, v) for k, v in scope.get("headers", []) if k.lower() != b"accept-encoding"]
        scope = dict(scope, headers=headers)

        start = {}
        chunks = []

        async def capture(message):
            if message["type"] == "http.response.start":
                start.update(message)
                return
            if message["type"] == "http.response.body":
                chunks.append(message.get("body", b""))
                if message.get("more_body"):
                    return
                body = b"".join(chunks)
                ctype = dict(start.get("headers", [])).get(b"content-type", b"")
                if b"text/html" in ctype:
                    body = body.replace(b"<title>Streamlit</title>", f"<title>{TITLE}</title>".encode(), 1)
                    body = body.replace(b"</head>", HEAD_TAGS + b"</head>", 1)
                new_headers = [(k, v) for k, v in start.get("headers", []) if k.lower() != b"content-length"]
                new_headers.append((b"content-length", str(len(body)).encode()))
                await send(dict(start, headers=new_headers))
                await send({"type": "http.response.body", "body": body})
                return
            await send(message)

        await self.inner(scope, receive, capture)


app = MetaTags(st.App("app.py"))
