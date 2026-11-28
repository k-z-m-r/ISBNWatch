"""Utility routes that are not tied to a specific resource."""

from fastapi import APIRouter

router = APIRouter(prefix="/utils", tags=["utils"])


@router.get("/health-check/")
async def health_check() -> bool:
    """Report that the service is up.

    Returns:
        Always True.
    """
    return True
