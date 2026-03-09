from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import candidate_routes

app = FastAPI(title="Candidate Name Extractor API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(candidate_routes.router, prefix="/api", tags=["candidates"])

@app.get("/")
async def root():
    return {"message": "Candidate Name Extractor API"}

