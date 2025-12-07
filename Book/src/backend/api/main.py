from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import rag, auth, translation
import os

app = FastAPI(title="Physical AI & Humanoid Robotics Textbook API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(rag.router, prefix="/api/v1", tags=["RAG"])
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(translation.router, prefix="/api/v1", tags=["Translation"])

@app.get("/")
def read_root():
    return {"message": "Physical AI & Humanoid Robotics Textbook API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}