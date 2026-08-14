from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.api import ingestion, refactor  # Import refactor router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CodeOracle API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingestion.router, prefix="/api/v1/ingest", tags=["Ingestion"])
app.include_router(refactor.router, prefix="/api/v1/refactor", tags=["Refactoring"])