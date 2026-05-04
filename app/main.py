"""FastAPI application entrypoint"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers import auth, business, chains, drugs, outlets, prices, stocks
from app.database import Base, engine

import app.models  # noqa: F401  # pylint: disable=unused-import  # register ORM with Base.metadata


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Pharmacy service", version="1.0.0", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(chains.router)
app.include_router(drugs.router)
app.include_router(outlets.router)
app.include_router(prices.router)
app.include_router(stocks.router)
app.include_router(business.router)