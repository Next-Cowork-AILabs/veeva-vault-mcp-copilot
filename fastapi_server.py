from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from Veeva import get_vault_session
import httpx
import traceback
import os
from dotenv import load_dotenv

load_dotenv()

VAULT_DNS = "partnersi-tcs-submissions.veevavault.com"
SESSION_ID = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Auto-authenticate with Veeva Vault on server startup"""
    global SESSION_ID
    try:
        username = os.getenv("VAULT_USERNAME")
        password = os.getenv("VAULT_PASSWORD")
        if username and password:
            SESSION_ID = await get_vault_session(username, password)
            print(f"✅ Authenticated with Veeva Vault successfully")
        else:
            print("⚠️  VAULT_USERNAME or VAULT_PASSWORD not set in .env — call POST /auth manually")
    except Exception as e:
        print(f"❌ Veeva auth failed on startup: {e}")
    yield


app = FastAPI(
    title="Veeva Vault MCP Server",
    version="1.0.0",
    description="Query and manage Veeva Vault documents via Copilot",
    openapi_version="3.0.3",
    lifespan=lifespan,
    servers=[
        {
            "url": "https://cyclothymic-grisel-nonoperative.ngrok-free.dev",
            "description": "ngrok static tunnel"
        }
    ]
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Skip ngrok browser warning for all responses
@app.middleware("http")
async def add_ngrok_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["ngrok-skip-browser-warning"] = "true"
    return response


# Global error handler — shows real error instead of blank 500
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "traceback": traceback.format_exc()}
    )


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "status": "Veeva Vault MCP Server is running",
        "authenticated": SESSION_ID is not None
    }


@app.post("/auth")
async def authenticate(username: str, password: str):
    """Manually authenticate with Veeva Vault (called automatically on startup if .env is set)"""
    global SESSION_ID
    SESSION_ID = await get_vault_session(username, password)
    return {"status": "authenticated"}


@app.get("/tools/query_documents")
async def query_documents(vql: str):
    """
    Run a VQL query against Veeva Vault.
    Example: SELECT id, name__v, status__v FROM documents LIMIT 5
    """
    if not SESSION_ID:
        return {"error": "Not authenticated. Call POST /auth first or set VAULT_USERNAME/VAULT_PASSWORD in .env"}
    url = f"https://{VAULT_DNS}/api/v24.1/query"
    headers = {
        "Authorization": SESSION_ID,
        "Content-Type": "application/x-www-form-urlencoded"
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, data={"q": vql}, headers=headers)
        resp.raise_for_status()
        return resp.json()


@app.get("/tools/get_document/{doc_id}")
async def get_document(doc_id: int):
    """
    Get full metadata for a specific Veeva Vault document by its ID.
    Example doc_id: 10001
    """
    if not SESSION_ID:
        return {"error": "Not authenticated. Call POST /auth first or set VAULT_USERNAME/VAULT_PASSWORD in .env"}
    url = f"https://{VAULT_DNS}/api/v24.1/objects/documents/{doc_id}"
    headers = {"Authorization": SESSION_ID}
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, headers=headers)
        resp.raise_for_status()
        return resp.json()
