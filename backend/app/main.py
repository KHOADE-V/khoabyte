import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from pathlib import Path
import os
from app.config import APP_NAME, APP_VERSION
from app.database import init_db, connection
from app.services.osint import domain_lookup, ip_lookup, github_lookup
from app.services.gemini import analyze

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"

app = FastAPI(title=APP_NAME, version=APP_VERSION,
              description="Plataforma de inteligência baseada em fontes públicas.")

# Origens extras liberadas via env var FRONTEND_ORIGINS (separadas por vírgula),
# ex: FRONTEND_ORIGINS=https://khoabyte.netlify.app
_extra_origins = [o.strip() for o in os.getenv("FRONTEND_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000", *_extra_origins],
    allow_origin_regex=r"https://.*\.netlify\.app",
    allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

class CaseInput(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)

class EvidenceInput(BaseModel):
    kind: str = Field(min_length=1, max_length=40)
    value: str = Field(min_length=1, max_length=500)
    notes: str = Field(default="", max_length=2000)
    source: str = Field(default="", max_length=300)

class ChatInput(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    context: dict = Field(default_factory=dict)

@app.get("/api/health")
def health():
    return {"status": "online", "application": APP_NAME, "version": APP_VERSION}

@app.get("/api/domain/{domain}")
async def domain(domain: str):
    try:
        return await domain_lookup(domain)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        raise HTTPException(502, f"Falha na consulta: {exc}")

@app.get("/api/ip/{ip}")
async def ip(ip: str):
    try:
        return await ip_lookup(ip)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        raise HTTPException(502, f"Falha na consulta: {exc}")

@app.get("/api/github/{username}")
async def github(username: str):
    try:
        return await github_lookup(username)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        raise HTTPException(502, f"Falha na consulta: {exc}")

@app.post("/api/cases")
def create_case(item: CaseInput):
    with connection() as db:
        cur = db.execute("INSERT INTO cases(title, description) VALUES (?, ?)",
                         (item.title, item.description))
        return {"id": cur.lastrowid, "title": item.title, "description": item.description, "status": "open"}

@app.get("/api/cases")
def list_cases():
    with connection() as db:
        rows = db.execute("SELECT * FROM cases ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]

@app.get("/api/cases/{case_id}/evidence")
def list_evidence(case_id: int):
    with connection() as db:
        exists = db.execute("SELECT id FROM cases WHERE id=?", (case_id,)).fetchone()
        if not exists:
            raise HTTPException(404, "Caso não encontrado.")
        rows = db.execute("SELECT * FROM evidence WHERE case_id=? ORDER BY id DESC", (case_id,)).fetchall()
        return [dict(row) for row in rows]

@app.post("/api/cases/{case_id}/evidence")
def add_evidence(case_id: int, item: EvidenceInput):
    with connection() as db:
        exists = db.execute("SELECT id FROM cases WHERE id=?", (case_id,)).fetchone()
        if not exists:
            raise HTTPException(404, "Caso não encontrado.")
        cur = db.execute(
            "INSERT INTO evidence(case_id, kind, value, notes, source) VALUES (?, ?, ?, ?, ?)",
            (case_id, item.kind, item.value, item.notes, item.source)
        )
        return {"id": cur.lastrowid, "case_id": case_id, **item.model_dump()}

@app.post("/api/ai/chat")
async def ai_chat(item: ChatInput):
    try:
        answer = await analyze(item.prompt, json.dumps(item.context, ensure_ascii=False))
        return {"answer": answer, "model": "Gemini"}
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except Exception as exc:
        raise HTTPException(502, f"Erro ao consultar Gemini: {exc}")

@app.get("/api/reports/cases/{case_id}")
def case_report(case_id: int):
    with connection() as db:
        case = db.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
        if not case:
            raise HTTPException(404, "Caso não encontrado.")
        evidence = db.execute("SELECT * FROM evidence WHERE case_id=?", (case_id,)).fetchall()
        return {"case": dict(case), "evidence": [dict(row) for row in evidence]}

app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
