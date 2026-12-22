
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import get_settings

from backend.api.routes import router
from backend.auth.routes import router as auth_router
from backend.workers.routes import router as worker_router
from backend.conversations.routes import router as conversation_router
from backend.history.routes import router as history_router
from backend.connections.routes import router as connection_router
from backend.connections.monitoring import router as monitoring_router
from backend.workspace.routes import router as workspace_router


from backend.security.middleware import (
    SecurityHeadersMiddleware,
    RequestSizeMiddleware
)


settings = get_settings()


app = FastAPI(
    title="SQLAgent API",
    description="LangGraph-powered Text-to-SQL Agent",
    version="1.0.0"
)


app.add_middleware(
    RequestSizeMiddleware,
    max_bytes=settings.max_request_bytes
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
    expose_headers=["Retry-After"]
)

app.add_middleware(SecurityHeadersMiddleware)


app.include_router(router)
app.include_router(conversation_router)
app.include_router(auth_router)
app.include_router(worker_router)
app.include_router(history_router)
app.include_router(connection_router)
app.include_router(monitoring_router)
app.include_router(workspace_router)


@app.get("/")
async def root():

    return {
        "message": "Welcome to SQLAgent API",
        "docs": "/docs"
    }
