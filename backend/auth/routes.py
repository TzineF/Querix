from fastapi import APIRouter, Depends



from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.get("/me")
async def get_me(
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "authenticated": True
    }