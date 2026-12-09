# RAG Document Intelligence

This project is separated into two independently runnable applications:

- `frontend/` - React + Vite user interface
- `backend/` - FastAPI RAG API

## Local setup

### 1. Configure the backend

Copy `backend/.env.example` to `backend/.env`, then set `GROQ_API_KEY`.

```powershell
cd D:\RAGMODEL\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

The backend health endpoint is `http://127.0.0.1:8000/health`.

### 2. Start the frontend

In a second terminal:

```powershell
cd D:\RAGMODEL\frontend
npm install
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

The frontend uses `VITE_API_URL` when it is set. Otherwise, it connects to
`http://127.0.0.1:8000`.

For example:

```text
VITE_API_URL=http://127.0.0.1:8000
```

## Usage

Upload a PDF through the frontend, wait for processing, then ask a question.
The uploaded PDF replaces `backend/sample.pdf` and rebuilds the local FAISS index.
