from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.routes import internal, router

app = FastAPI(title="Level Up API", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type", "X-Timezone"],
    expose_headers=["Content-Disposition"],
)


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """A bad request body is answered like a rule error: `detail` is one readable message."""
    first = exc.errors()[0]
    field = ".".join(str(p) for p in first["loc"] if p not in ("body", "query", "path"))
    return JSONResponse({"detail": f"{field}: {first['msg']}" if field else first["msg"]}, status_code=422)


@app.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    """Liveness + database check. The boot screen calls this first to wake the server."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "version": app.version}


app.include_router(router)
app.include_router(internal)
