import sqlite3
from datetime import datetime
from typing import Optional, List, Dict
import json

DATABASE_PATH = "sncf_monitor.db"

def init_database():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            google_id TEXT UNIQUE,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT,
            name TEXT,
            picture TEXT,
            auth_type TEXT DEFAULT 'email',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS monitors (
            id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            origin TEXT NOT NULL,
            origin_code TEXT NOT NULL,
            destination TEXT NOT NULL,
            destination_code TEXT NOT NULL,
            dates TEXT NOT NULL,
            time_start TEXT NOT NULL,
            time_end TEXT NOT NULL,
            notification_type TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            check_interval INTEGER DEFAULT 180,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_or_create_user(google_id: str, email: str, name: str = None, picture: str = None) -> int:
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

def create_email_user(email: str, password_hash: str, name: str) -> int:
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

def update_last_login(user_id: int):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('UPDATE users SET last_login = ? WHERE id = ?', (datetime.now(), user_id))
    
    conn.commit()
    conn.close()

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

def save_monitor(monitor_id: str, user_id: int, config: Dict):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO monitors (
            id, user_id, origin, origin_code, destination, destination_code,
            dates, time_start, time_end, notification_type, email, phone, check_interval
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        monitor_id,
        user_id,
        config.get('origin', ''),
        config.get('origin_code', ''),
        config.get('destination', ''),
        config.get('destination_code', ''),
        json.dumps(config.get('dates', [])),
        config.get('time_start', '08:00'),
        config.get('time_end', '20:00'),
        config.get('notification_type', 'email'),
        config.get('email'),
        config.get('phone'),
        config.get('check_interval', 180)
    ))
    
    conn.commit()
    conn.close()

def get_user_monitors(user_id: int) -> List[Dict]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM monitors WHERE user_id = ? AND status = "active"', (user_id,))
    results = cursor.fetchall()
    conn.close()
    
    monitors = []
    for row in results:
        monitor = dict(row)
        monitor['dates'] = json.loads(monitor['dates'])
        monitors.append(monitor)
    
    return monitors

def delete_monitor(monitor_id: str, user_id: int) -> bool:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        'UPDATE monitors SET status = "stopped" WHERE id = ? AND user_id = ?',
        (monitor_id, user_id)
    )
    
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    
    return affected > 0

def get_all_active_monitors() -> List[Dict]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM monitors WHERE status = "active"')
    results = cursor.fetchall()
    conn.close()
    
    monitors = []
    for row in results:
        monitor = dict(row)
        monitor['dates'] = json.loads(monitor['dates'])
        monitors.append(monitor)
    
    return monitors
