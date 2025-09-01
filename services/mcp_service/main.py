import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.logging_config import setup_logging
from shared.exception_handlers import setup_global_exception_handling
from src.api.v1.endpoints import mcp, llm

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="MCP Service",
    description="MCP tools and LLM endpoints",
    version=settings.API_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_global_exception_handling("mcp-service", app)

app.include_router(mcp.router, prefix="/mcp", tags=["MCP"])
app.include_router(llm.router, prefix="/llm", tags=["LLM"])


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "mcp-service"}


@app.get("/ready")
def ready():
    return {"status": "ready", "service": "mcp-service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=settings.ENVIRONMENT == "development")


