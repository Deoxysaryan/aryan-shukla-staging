# Ask Aryan staging service

Private Apple Silicon inference host only. The GitHub Pages site cannot execute Python.
Run with uv run backend/server.py after setting ARYAN_VOICE_FILE to an absolute private WAV path outside this checkout. Never put recordings or secrets here.
Keep port 8765 loopback only. Use an HTTPS reverse proxy with streaming enabled, request limits, abuse controls, and no request body logging. Allow OPTIONS and POST /ask from https://deoxysaryan.github.io. CORS alone is not authentication.
Set the staging endpoint in pixel.js only after evaluating generated speech and securing the proxy. Do not enable production.
The server holds up to eight messages in memory per session for up to 64 sessions, until eviction or restart. It accepts text only. No raw text-to-speech endpoint should be exposed.

