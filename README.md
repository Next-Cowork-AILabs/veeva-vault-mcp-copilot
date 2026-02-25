# veeva-vault-mcp-copilot
FastAPI MCP Server connecting Veeva Vault to Microsoft Copilot

# Veeva Vault MCP Server — Microsoft Copilot Integration

A FastAPI-based MCP (Model Context Protocol) server that connects 
**Veeva Vault** to **Microsoft Copilot Studio**, enabling natural 
language querying of pharmaceutical documents.

## 🏗️ Architecture
```
Microsoft Copilot Studio
        ↓
   ngrok tunnel
        ↓
FastAPI MCP Server (localhost:8000)
        ↓
   Veeva Vault REST API
```

## ✨ Features

- Natural language document search via Copilot
- VQL query execution against Veeva Vault
- Document metadata retrieval by ID
- Auto-authentication on startup
- OpenAPI 3.0.3 spec for Copilot Studio integration

## 🛠️ Tech Stack

- Python, FastAPI, httpx
- Veeva Vault REST API
- Microsoft Copilot Studio
- ngrok static tunnel
- Cloudflare Tunnel

## 🚀 Setup

1. Clone the repo
2. Create `.env` file:
```
VAULT_USERNAME=your@email.com
VAULT_PASSWORD=yourpassword
```
3. Install dependencies:
```bash
pip install fastapi uvicorn httpx python-dotenv
```
4. Run the server:
```bash
uvicorn fastapi_server:app --host 0.0.0.0 --port 8000 --reload
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tools/query_documents?vql=...` | Run VQL query |
| GET | `/tools/get_document/{doc_id}` | Get document metadata |
| POST | `/auth` | Manual authentication |

## 🔗 Copilot Integration

Upload `/openapi.json` to Microsoft Copilot Studio as a REST API 
action to enable natural language Veeva Vault queries.
