from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.api import ingestion, ai  # import your router modules

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CodeOracle API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with specific frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingestion.router, prefix="/api/v1/ingest", tags=["Ingestion"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["AI"])