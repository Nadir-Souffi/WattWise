from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import analytics, bills, chat, extract, insights
from app.db import models  # noqa: F401  (importing registers the tables)
from app.db.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bill Insight API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8501"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bills.router)
app.include_router(extract.router)
app.include_router(analytics.router)
app.include_router(insights.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {"message": "Bill Insight API is running"}