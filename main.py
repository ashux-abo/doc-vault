from fastapi import FastAPI

import models
from auth import router as auth_router
from database import Base, engine
from files import router as files_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Doc Vault")
app.include_router(auth_router)
app.include_router(files_router)

@app.get("/health")
def health():
    return {"status":"ok"}