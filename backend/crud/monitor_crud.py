import sqlite3
import json
from typing import List, Dict, Optional
from datetime import datetime

DATABASE_PATH = "sncf_monitor.db"

def create_monitor(monitor_id: str, user_id: int, config: Dict) -> bool:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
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
        return True
    except Exception as e:
        conn.close()
        return False

def get_monitors_by_user(user_id: int) -> List[Dict]:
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

def get_monitor_by_id(monitor_id: str) -> Optional[Dict]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM monitors WHERE id = ?', (monitor_id,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        monitor = dict(result)
        monitor['dates'] = json.loads(monitor['dates'])
        return monitor
    return None
