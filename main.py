from fastapi import FastAPI
from files import router as files_router

import models
from auth import router as auth_router
from database import Base, engine

import utils.transport
import utils.session

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Doc Vault")
app.include_router(auth_router)
app.include_router(files_router)

@app.get("/health")
def health():
    return {"status":"ok"}