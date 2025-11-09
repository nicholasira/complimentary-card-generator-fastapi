from fastapi import FastAPI, Depends, HTTPException, status
from starlette.middleware.sessions import SessionMiddleware

from database.config import create_db_and_tables

app = FastAPI(
    title="Complimentary Card Generator API",
    description="An API to generate complimentary cards using AI.",
    version="1.0.0",
)

# app.add_middleware()

@app.on_event("startup")
async def startup_event():
    create_db_and_tables()


@app.get("/")
async def read_root():
    return {"message": "Welcome to the Complimentary Card Generator API!"}