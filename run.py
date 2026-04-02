#!/usr/bin/env python3
"""Lancer le serveur ink-dashboard."""

import uvicorn

from server.config import HOST, PORT

if __name__ == "__main__":
    uvicorn.run("server.main:app", host=HOST, port=PORT, reload=True)
