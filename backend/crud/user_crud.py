import sqlite3
from typing import Optional, Dict
from datetime import datetime

DATABASE_PATH = "sncf_monitor.db"

def create_email_user(email: str, password_hash: str, name: str) -> Optional[int]:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            'INSERT INTO users (email, password_hash, name, auth_type) VALUES (?, ?, ?, ?)',
            (email, password_hash, name, 'email')
        )
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def get_or_create_google_user(google_id: str, email: str, name: str = None, picture: str = None) -> int:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT id FROM users WHERE google_id = ?', (google_id,))
    result = cursor.fetchone()
    
    if result:
        user_id = result[0]
        cursor.execute(
            'UPDATE users SET last_login = ?, name = ?, picture = ?, auth_type = ? WHERE id = ?',
            (datetime.now(), name, picture, 'google', user_id)
        )
    else:
        cursor.execute(
            'INSERT INTO users (google_id, email, name, picture, auth_type) VALUES (?, ?, ?, ?, ?)',
            (google_id, email, name, picture, 'google')
        )
        user_id = cursor.lastrowid
    
    conn.commit()
    conn.close()
    return user_id

def get_user_by_email(email: str) -> Optional[Dict]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return dict(result)
    return None

def get_user_by_id(user_id: int) -> Optional[Dict]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return dict(result)
    return None

def update_last_login(user_id: int):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('UPDATE users SET last_login = ? WHERE id = ?', (datetime.now(), user_id))
    
    conn.commit()
    conn.close()
