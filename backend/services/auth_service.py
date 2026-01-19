import bcrypt
from typing import Optional, Dict
from crud.user_crud import (
    create_email_user, 
    get_user_by_email, 
    get_or_create_google_user,
    update_last_login
)
from auth import create_access_token

def register_user(email: str, password: str, name: str) -> Dict:
    existing_user = get_user_by_email(email)
    if existing_user:
        return {"success": False, "error": "Email already registered"}
    
    if len(password) < 6:
        return {"success": False, "error": "Password must be at least 6 characters"}
    
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user_id = create_email_user(email, password_hash, name)
    
    if not user_id:
        return {"success": False, "error": "Failed to create user"}
    
    token = create_access_token(data={
        "user_id": user_id,
        "email": email,
        "name": name
    })
    
    return {
        "success": True,
        "token": token,
        "user": {
            "id": user_id,
            "email": email,
            "name": name
        }
    }

def login_user(email: str, password: str) -> Dict:
    user = get_user_by_email(email)
    
    if not user:
        return {"success": False, "error": "Invalid email or password"}
    
    if user.get('auth_type') == 'google':
        return {"success": False, "error": "This account uses Google Sign-In. Please use 'Continue with Google'"}
    
    if not user.get('password_hash'):
        return {"success": False, "error": "Invalid email or password"}
    
    if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        return {"success": False, "error": "Invalid email or password"}
    
    update_last_login(user['id'])
    
    token = create_access_token(data={
        "user_id": user['id'],
        "email": user['email'],
        "name": user['name']
    })
    
    return {
        "success": True,
        "token": token,
        "user": {
            "id": user['id'],
            "email": user['email'],
            "name": user['name'],
            "picture": user.get('picture')
        }
    }

def google_oauth_user(google_id: str, email: str, name: str, picture: str) -> Dict:
    user_id = get_or_create_google_user(google_id, email, name, picture)
    
    token = create_access_token(data={
        "user_id": user_id,
        "email": email,
        "name": name
    })
    
    return {
        "success": True,
        "token": token,
        "user_id": user_id
    }
