from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr
import httpx
import os
import bcrypt
from auth import create_access_token, get_current_user
from database import get_or_create_user, create_email_user, get_user_by_email, update_last_login

router = APIRouter(prefix="/auth", tags=["authentication"])

GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
GOOGLE_REDIRECT_URI = os.getenv('GOOGLE_REDIRECT_URI', 'http://localhost:8000/auth/google/callback')
FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3000')

@router.get("/google/login")
async def google_login():
    google_auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={GOOGLE_CLIENT_ID}&"
        f"redirect_uri={GOOGLE_REDIRECT_URI}&"
        f"response_type=code&"
        f"scope=openid%20email%20profile&"
        f"access_type=offline"
    )
    return RedirectResponse(url=google_auth_url)

@router.get("/google/callback")
async def google_callback(code: str):
    token_url = "https://oauth2.googleapis.com/token"
    
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            token_url,
            data={
                "code": code,
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "redirect_uri": GOOGLE_REDIRECT_URI,
                "grant_type": "authorization_code"
            }
        )
        
        if token_response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to get access token")
        
        token_data = token_response.json()
        access_token = token_data.get("access_token")
        
        user_info_response = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        if user_info_response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to get user info")
        
        user_info = user_info_response.json()
        
        user_id = get_or_create_user(
            google_id=user_info.get("id"),
            email=user_info.get("email"),
            name=user_info.get("name"),
            picture=user_info.get("picture")
        )
        
        jwt_token = create_access_token(data={
            "user_id": user_id,
            "email": user_info.get("email"),
            "name": user_info.get("name")
        })
        
        return RedirectResponse(url=f"{FRONTEND_URL}?token={jwt_token}")

@router.get("/me")
async def get_current_user_info(user_id: int = Depends(get_current_user)):
    from database import get_user_by_id
    user = get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user["id"],
        "email": user["email"],
        "name": user["name"],
        "picture": user["picture"]
    }

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/register")
async def register(request: RegisterRequest):
    existing_user = get_user_by_email(request.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    if len(request.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    password_hash = bcrypt.hashpw(request.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    user_id = create_email_user(request.email, password_hash, request.name)
    
    if not user_id:
        raise HTTPException(status_code=500, detail="Failed to create user")
    
    jwt_token = create_access_token(data={
        "user_id": user_id,
        "email": request.email,
        "name": request.name
    })
    
    return {
        "token": jwt_token,
        "user": {
            "id": user_id,
            "email": request.email,
            "name": request.name
        }
    }

@router.post("/login")
async def login(request: LoginRequest):
    user = get_user_by_email(request.email)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if user.get('auth_type') == 'google':
        raise HTTPException(status_code=400, detail="This account uses Google Sign-In. Please use 'Continue with Google'")
    
    if not user.get('password_hash'):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not bcrypt.checkpw(request.password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    update_last_login(user['id'])
    
    jwt_token = create_access_token(data={
        "user_id": user['id'],
        "email": user['email'],
        "name": user['name']
    })
    
    return {
        "token": jwt_token,
        "user": {
            "id": user['id'],
            "email": user['email'],
            "name": user['name'],
            "picture": user.get('picture')
        }
    }
