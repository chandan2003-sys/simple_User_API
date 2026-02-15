from fastapi import FastAPI
from app.routes import router

app = FastAPI(title="FastAPI + MongoDB + Redis")

@app.get("/")
def root():
    return {"message": "API running with MongoDB & Redis"}

app.include_router(router)
