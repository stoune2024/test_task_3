from fastapi import FastAPI, Request
from app.routers.db import router as db_router
from app.routers.tron import router as tron_router

app = FastAPI()

app.include_router(db_router)
app.include_router(tron_router)