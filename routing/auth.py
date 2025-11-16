from fastapi import APIRouter, Depends, HTTPException, Request

from auth.google_oauth import get_current_user
from database.models.user import User


router = APIRouter()

@router.get("/profile")
async def get_profile(user: User = Depends(get_current_user)):
    """Fetches the profile of the currently authenticated user."""
    user = { "email": user.email, "full_name": user.full_name, "picture": user.picture } # type: ignore
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return {"user": user}

@router.get("/logout")
async def logout(request: Request):
    """Logs out the current user by clearing the session."""
    request.session.pop("user", None)
    request.session.clear()
    return {"message": "Logged out successfully"}