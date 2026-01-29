from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import create_db_and_tables
from app.routers import project_routers, place_routers

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(project_routers.router)
app.include_router(place_routers.router)

@app.get("/")
def root():
    return {"status": "ok"}
