from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.routes import health, jobs, onboarding, webhook
from app.services.scheduler import scheduler_service


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    scheduler_service.start()
    yield
    scheduler_service.shutdown()


app = FastAPI(
    title="CarePing API",
    description="Daily medicine check-ins via WhatsApp",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(onboarding.router)
app.include_router(webhook.router)
app.include_router(jobs.router)
