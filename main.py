from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from auth.google_oauth import router as google_auth_router
from routing.auth import router as auth_router
from routing.user import router as user_router

from database.config import create_db_and_tables
from config import settings

app = FastAPI(
    title="Complimentary Card Generator API",
    description="An API to generate complimentary cards using AI.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=3600,
)

app.include_router(auth_router)
app.include_router(google_auth_router)
app.include_router(user_router)

@app.on_event("startup")
async def startup_event():
    create_db_and_tables()


@app.get("/")
async def read_root():
    return {"message": "Welcome to the Complimentary Card Generator API!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)