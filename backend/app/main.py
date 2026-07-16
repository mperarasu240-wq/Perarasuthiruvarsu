from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base

# Import all routers
from app.routers import auth, donors, hospitals, inventory, donations, requests
from app.routers import match, alerts, responses, confirmed_donors, camps, dashboard


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(title="Blood Donor Management System", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(donors.router)
app.include_router(hospitals.router)
app.include_router(inventory.router)
app.include_router(donations.router)
app.include_router(requests.router)
app.include_router(match.router)
app.include_router(alerts.router)
app.include_router(responses.router)
app.include_router(confirmed_donors.router)
app.include_router(camps.router)
app.include_router(dashboard.router)


@app.get("/")
async def root():
    return {"message": "Blood Donor Management API", "version": "1.0.0"}


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}
