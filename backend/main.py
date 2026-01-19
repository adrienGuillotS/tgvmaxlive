from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio
import os
from dotenv import load_dotenv
from authlib.integrations.starlette_client import OAuth
import httpx

from auth import create_access_token, get_current_user
from database import (
    init_database, get_or_create_user, save_monitor, 
    get_user_monitors, delete_monitor, get_user_by_id
)

load_dotenv()
init_database()

app = FastAPI(title="SNCF Max Jeune Monitor API")

from routes_auth import router as auth_router
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth = OAuth()
oauth.register(
    name='google',
    client_id=os.getenv('GOOGLE_CLIENT_ID'),
    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

active_monitors = {}

class TimeRange(BaseModel):
    start: str
    end: str

class MonitorConfig(BaseModel):
    origin: str
    destination: str
    dates: List[str]
    time_range: TimeRange
    notification_type: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    check_interval: int = 180

class TrainProposal(BaseModel):
    arr: str
    count: int
    dep: str
    dest: str
    num: str
    orig: str
    type: str

def get_sncf_headers():
    return {
        "accept": "application/json",
        "accept-language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "priority": "u=1, i",
        "referer": "https://www.maxjeune-tgvinoui.sncf/sncf-connect/max-planner",
        "sec-ch-device-memory": "8",
        "sec-ch-ua": '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
        "sec-ch-ua-arch": "arm",
        "sec-ch-ua-full-version-list": '"Google Chrome";v="143.0.7499.170", "Chromium";v="143.0.7499.170", "Not A(Brand";v="24.0.0.0"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-model": '""',
        "sec-ch-ua-platform": '"macOS"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        "x-client-app": "MAX_JEUNE",
        "x-client-app-version": "2.47.4",
        "x-distribution-channel": "OUI",
        "x-syg-correlation-id": "82e7c879-83ad-41cf-8e15-a75077a4b889"
    }

def get_sncf_cookies():
    return {
        "didomi_token": "eyJ1c2VyX2lkIjoiMTliYzIyNTAtNjkxOS02NTQ3LWIzYTItZmQ3NGE2MGE5MzFiIiwiY3JlYXRlZCI6IjIwMjYtMDEtMTVUMTQ6NTI6NDUuMDczWiIsInVwZGF0ZWQiOiIyMDI2LTAxLTE1VDE0OjUyOjQ2LjUyOVoiLCJ2ZW5kb3JzIjp7ImVuYWJsZWQiOlsiYzptaWQiLCJjOmRhdGFkb2ciXX0sInB1cnBvc2VzIjp7ImVuYWJsZWQiOlsibW9uaXRvcmluZyIsImFuYWx5dGljcyJdfSwidmVyc2lvbiI6Mn0=",
        "euconsent-v2": "CQeEcwAQeEcwAAHABBENCNFgAAAAAAAAAAAAAAAXsgKgA4AGaAZ8BKoDtgHcgPPAgoBGkCRAElAJRgUWAo4BTUCrIFYAK-gWrAt4BewAAAAA.YAAAAAAAAAAA",
        "datadome": "TwJnqLd5yifmwaIed41LwOSwLyZw15TrGazTd83FIuvYEQEKSm13QmS3AYEbIgEYvGFwWAGeYQn5uN51seHCsdHMrV7HdeA2f~J1GFsa1tWeOUQWjPyhwT0ml31DZR6n",
        "_dd_s": "aid=3b1cbf73-adf0-40cd-833e-1cdf3492c25e&rum=0&expire=1768490715410"
    }

def check_sncf_api(origin: str, destination: str, departure_date: str):
    url = "https://www.maxjeune-tgvinoui.sncf/api/public/refdata/search-freeplaces-proposals"
    headers = get_sncf_headers()
    cookies = get_sncf_cookies()
    
    params = {
        "destination": destination,
        "origin": origin,
        "departureDateTime": departure_date
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, cookies=cookies, timeout=10)
        print(f"[SEARCH API] Status: {response.status_code}")
        
        if response.status_code == 200:
            return {"success": True, "data": response.json().get('proposals', [])}
        else:
            error_msg = f"API SNCF erreur {response.status_code}"
            print(f"[SEARCH API] Error: {error_msg}")
            print(f"[SEARCH API] Response: {response.text[:500]}")
            return {"success": False, "error": error_msg, "details": response.text[:200]}
    except requests.exceptions.Timeout:
        error_msg = "Timeout: L'API SNCF ne répond pas"
        print(f"[SEARCH API] {error_msg}")
        return {"success": False, "error": error_msg}
    except requests.exceptions.ConnectionError:
        error_msg = "Erreur de connexion à l'API SNCF"
        print(f"[SEARCH API] {error_msg}")
        return {"success": False, "error": error_msg}
    except Exception as e:
        error_msg = f"Erreur inattendue: {str(e)}"
        print(f"[SEARCH API] {error_msg}")
        return {"success": False, "error": error_msg}

def get_stations(label: str = ""):
    url = "https://www.maxjeune-tgvinoui.sncf/api/public/refdata/freeplaces-stations"
    headers = get_sncf_headers()
    cookies = get_sncf_cookies()
    
    params = {}
    if label:
        params["label"] = label
    
    try:
        print(f"[STATIONS API] URL: {url}")
        print(f"[STATIONS API] Params: {params}")
        response = requests.get(url, params=params, headers=headers, cookies=cookies, timeout=10)
        print(f"[STATIONS API] Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"Sucess : {response.json()}")
            return {"success": True, "data": response.json()}
        else:
            error_msg = f"API SNCF erreur {response.status_code}"
            print(f"[STATIONS API] Error: {error_msg}")
            print(f"[STATIONS API] Response: {response.text[:500]}")
            return {"success": False, "error": error_msg, "details": response.text[:200]}
    except requests.exceptions.Timeout:
        error_msg = "Timeout: L'API SNCF ne répond pas"
        print(f"[STATIONS API] {error_msg}")
        return {"success": False, "error": error_msg}
    except requests.exceptions.ConnectionError:
        error_msg = "Erreur de connexion à l'API SNCF"
        print(f"[STATIONS API] {error_msg}")
        return {"success": False, "error": error_msg}
    except Exception as e:
        error_msg = f"Erreur inattendue: {str(e)}"
        print(f"[STATIONS API] {error_msg}")
        return {"success": False, "error": error_msg}

def filter_by_time(proposals: List[dict], time_start: str, time_end: str) -> List[dict]:
    filtered = []
    for proposal in proposals:
        dep_time = datetime.strptime(proposal['dep'], '%Y-%m-%dT%H:%M')
        start_time = datetime.strptime(time_start, '%H:%M').time()
        end_time = datetime.strptime(time_end, '%H:%M').time()
        
        if start_time <= dep_time.time() <= end_time:
            filtered.append(proposal)
    return filtered

def send_email_notification(email: str, proposals: List[dict]):
    try:
        msg = MIMEMultipart()
        msg['From'] = os.getenv("SENDER_EMAIL")
        msg['To'] = email
        msg['Subject'] = f"🚄 {len(proposals)} train(s) disponible(s) - SNCF Max Jeune"
        
        body = "Des places sont disponibles !\n\n"
        for proposal in proposals:
            body += f"Train {proposal['num']} - {proposal['type']}\n"
            body += f"  Départ: {proposal['dep']} de {proposal['orig']}\n"
            body += f"  Arrivée: {proposal['arr']} à {proposal['dest']}\n"
            body += f"  Places: {proposal['count']}\n\n"
        
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(os.getenv("SMTP_SERVER", "smtp.gmail.com"), int(os.getenv("SMTP_PORT", "587")))
        server.starttls()
        server.login(os.getenv("SENDER_EMAIL"), os.getenv("SENDER_PASSWORD"))
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

def send_sms_notification(phone: str, proposals: List[dict]):
    try:
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        from_phone = os.getenv("TWILIO_PHONE_NUMBER")
        
        from twilio.rest import Client
        client = Client(account_sid, auth_token)
        
        message_body = f"{len(proposals)} train(s) disponible(s) SNCF Max Jeune!\n"
        for p in proposals[:3]:
            message_body += f"Train {p['num']} à {p['dep'][:16]}\n"
        
        client.messages.create(
            body=message_body,
            from_=from_phone,
            to=phone
        )
        return True
    except Exception as e:
        print(f"SMS error: {e}")
        return False

async def monitor_task(monitor_id: str, config: MonitorConfig):
    notified = False
    
    while monitor_id in active_monitors:
        for date in config.dates:
            result = check_sncf_api(config.origin, config.destination, date)
            
            if result and result.get('success'):
                proposals = result.get('data', [])
                filtered = filter_by_time(proposals, config.time_range.start, config.time_range.end)
                
                if filtered and not notified:
                    if config.notification_type == "email" and config.email:
                        send_email_notification(config.email, filtered)
                    elif config.notification_type == "sms" and config.phone:
                        send_sms_notification(config.phone, filtered)
                    elif config.notification_type == "both":
                        if config.email:
                            send_email_notification(config.email, filtered)
                        if config.phone:
                            send_sms_notification(config.phone, filtered)
                    
                    notified = True
                    active_monitors[monitor_id]["last_notification"] = datetime.now().isoformat()
                    active_monitors[monitor_id]["found_trains"] = len(filtered)
                elif not filtered:
                    notified = False
        
        await asyncio.sleep(config.check_interval)

@app.post("/api/monitor/start")
async def start_monitor(
    config: MonitorConfig, 
    background_tasks: BackgroundTasks,
    user_id: int = Depends(get_current_user)
):
    monitor_id = f"{config.origin}_{config.destination}_{datetime.now().timestamp()}"
    
    monitor_data = {
        "origin": config.origin,
        "origin_code": config.origin,
        "destination": config.destination,
        "destination_code": config.destination,
        "dates": config.dates,
        "time_start": config.time_range.start,
        "time_end": config.time_range.end,
        "notification_type": config.notification_type,
        "email": config.email,
        "phone": config.phone,
        "check_interval": config.check_interval
    }
    
    save_monitor(monitor_id, user_id, monitor_data)
    
    active_monitors[monitor_id] = {
        "config": config.dict(),
        "user_id": user_id,
        "started_at": datetime.now().isoformat(),
        "status": "active",
        "last_notification": None,
        "found_trains": 0
    }
    
    background_tasks.add_task(monitor_task, monitor_id, config)
    
    return {
        "monitor_id": monitor_id,
        "message": "Monitoring started successfully",
        "config": config.dict()
    }

@app.delete("/api/monitor/stop/{monitor_id}")
async def stop_monitor(monitor_id: str, user_id: int = Depends(get_current_user)):
    if monitor_id in active_monitors:
        if active_monitors[monitor_id].get("user_id") != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to stop this monitor")
        
        delete_monitor(monitor_id, user_id)
        del active_monitors[monitor_id]
        return {"message": "Monitor stopped successfully"}
    raise HTTPException(status_code=404, detail="Monitor not found")

@app.get("/api/monitor/status")
async def get_all_monitors():
    return {"monitors": active_monitors}

@app.get("/api/monitor/status/{monitor_id}")
async def get_monitor_status(monitor_id: str):
    if monitor_id in active_monitors:
        return active_monitors[monitor_id]
    raise HTTPException(status_code=404, detail="Monitor not found")

@app.post("/api/search")
async def search_trains(
    origin: str,
    destination: str,
    departure_date: str,
    time_start: str = "00:00",
    time_end: str = "23:59"
):
    result = check_sncf_api(origin, destination, departure_date)
    
    if not result or not result.get('success'):
        error_msg = result.get('error', 'Erreur inconnue') if result else 'Erreur de connexion'
        details = result.get('details', '') if result else ''
        raise HTTPException(
            status_code=500, 
            detail={
                "message": error_msg,
                "details": details
            }
        )
    
    proposals = result.get('data', [])
    filtered = filter_by_time(proposals, time_start, time_end)
    
    return {
        "total": len(proposals),
        "filtered": len(filtered),
        "trains": filtered
    }

@app.get("/api/stations")
async def search_stations(label: str = ""):
    result = get_stations(label)
    
    if not result or not result.get('success'):
        error_msg = result.get('error', 'Erreur inconnue') if result else 'Erreur de connexion'
        details = result.get('details', '') if result else ''
        raise HTTPException(
            status_code=500,
            detail={
                "message": error_msg,
                "details": details
            }
        )
    
    return result.get('data', {})

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "active_monitors": len(active_monitors)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
