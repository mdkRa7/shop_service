import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from config.logging import setup_root_logger
from infrastructure.clients import redis
from infrastructure.database.engine import dispose
from presentation.api.exception_handlers import register_exception_handlers
from presentation.api.v1 import router


@asynccontextmanager
async def lifespan(app: FastAPI):

    yield
    await redis.aclose()
    await dispose()


app = FastAPI(lifespan=lifespan)
setup_root_logger(level=logging.INFO)
register_exception_handlers(app)

if settings.cors.origins_list:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors.origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_conf.host,
        port=settings.api_conf.port,
        reload=True,
    )
