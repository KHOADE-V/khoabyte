# Architecture

Browser UI -> FastAPI -> public-data service adapters -> external public APIs.
FastAPI -> SQLite for local cases/evidence.
FastAPI -> Google Gemini API for optional evidence analysis.

External sources:
- RDAP: https://rdap.org/
- Certificate Transparency search: https://crt.sh/
- GitHub REST API: https://api.github.com/
- DNS: resolver configured by the host OS.

The app is local-first. Do not expose it publicly without authentication and a security review.
