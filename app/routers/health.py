from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.dependencies.database import get_db

router = APIRouter(
    prefix="/api/v1/health",
    tags=["Health"]
)


@router.get("/")
def health_check(db: Session = Depends(get_db)):

    try:
        db.execute(text("SELECT 1"))

        return {
            "application": "running",
            "database": "connected",
            "status": "healthy"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "application": "running",
                "database": "disconnected",
                "status": "unhealthy"
            }
        )