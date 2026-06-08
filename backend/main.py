from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

load_dotenv()

from services import mongodb_service
from routes import audit, reports

@asynccontextmanager
async def lifespan(app: FastAPI):
    await mongodb_service.connect()
    yield
    await mongodb_service.disconnect()

app = FastAPI(
    title="NeuroGuard AI Safety Platform",
    description="Advanced Multi-Agent AI Safety Audit System",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(audit.router)
app.include_router(reports.router)

@app.get("/health")
async def health():
    return {
        "status": "operational",
        "service": "NeuroGuard AI Safety Platform",
        "version": "2.0.0",
        "agents": ["planner", "bias", "privacy", "security", "compliance", "governor", "debate", "report"]
    }
