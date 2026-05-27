from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.supabase_client import supabase_service

router = APIRouter(prefix="/api/auth", tags=["auth"])

class UserSync(BaseModel):
    """Sync user data after OAuth"""
    user_id: str  # Supabase Auth user ID
    email: str
    auth_provider: str  # 'google' or 'apple'
    profile_name: str = None

@router.post("/sync")
async def sync_user(user_data: UserSync):
    """
    Called by iOS after successful OAuth.
    Creates or updates user in our users table.
    """
    
    try:
        user = await supabase_service.get_or_create_user(
            email=user_data.email,
            auth_provider=user_data.auth_provider,
            profile_name=user_data.profile_name
        )
        
        return {
            "success": True,
            "user": user
        }
        
    except Exception as e:
        print(f"❌ User sync error: {e}")
        raise HTTPException(status_code=500, detail=str(e))