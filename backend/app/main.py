from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.interview_routes import router as interview_router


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
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    interview_router
)


@app.get("/")
def root():

    return {
        "message": "AI Interview API is running"
    }