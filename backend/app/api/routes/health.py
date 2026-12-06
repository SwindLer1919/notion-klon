from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Sunucunun ayakta olduğunu gösteren basit uç nokta."""
    return {"status": "ok"}
