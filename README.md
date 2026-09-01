# pgAgi Interview AI Project

Resume-driven AI technical interview application using FastAPI, React/Vite, Gemini, semantic retrieval, and ChromaDB.

## Run locally

Backend:

```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload
```

Frontend with Docker:

```powershell
cd frontend
docker build -t pgagi-frontend .
docker run --rm -p 5173:80 pgagi-frontend
```

The backend requires a local `backend/.env` containing the configured Gemini API key. See `pgAGi_Gamma_Hiring_Manager_Prompt.txt` for the architecture and end-to-end implementation overview.