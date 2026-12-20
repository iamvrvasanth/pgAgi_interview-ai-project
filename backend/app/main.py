from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request

from app.api.interview_routes import interview_service, router as interview_router
from app.interview.session_store import AppwriteSessionStore
from app.models.schemas import CandidateProfile


app = FastAPI(
    title="AI Interview System",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r"https://.*\.(?:vercel\.app|appwrite\.network)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def persist_function_sessions(request: Request, call_next):
    """Load and save the request's interview session through Appwrite TablesDB."""
    store = AppwriteSessionStore.from_request(request)
    session_id = store.session_id_from_path(request.url.path) if store else None
    sessions = {}
    if store and session_id:
        session = store.load(session_id)
        if session is not None:
            candidate = session.get("candidate")
            if isinstance(candidate, dict):
                session["candidate"] = CandidateProfile.model_validate(candidate)
            sessions[session_id] = session

    manager = interview_service.session_manager
    token = manager.use_sessions(sessions)
    try:
        response = await call_next(request)
        if store:
            for session in sessions.values():
                store.save(session)
        return response
    finally:
        manager.reset_sessions(token)


app.include_router(
    interview_router
)


@app.get("/")
def root():

    return {
        "message": "AI Interview API is running"
    }
