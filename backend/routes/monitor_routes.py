from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from datetime import datetime
from models.schemas import MonitorConfig
from crud.monitor_crud import create_monitor, get_monitors_by_user, delete_monitor
from services.monitor_service import run_monitor_task
from auth import get_current_user

router = APIRouter(prefix="/api/monitor", tags=["monitoring"])

active_monitors = {}

@router.post("/start")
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
    
    create_monitor(monitor_id, user_id, monitor_data)
    
    active_monitors[monitor_id] = {
        "config": config.dict(),
        "user_id": user_id,
        "started_at": datetime.now().isoformat(),
        "status": "active",
        "last_notification": None,
        "found_trains": 0
    }
    
    background_tasks.add_task(run_monitor_task, monitor_id, config.dict(), active_monitors)
    
    return {
        "monitor_id": monitor_id,
        "message": "Monitoring started successfully",
        "config": config.dict()
    }

@router.delete("/stop/{monitor_id}")
async def stop_monitor(monitor_id: str, user_id: int = Depends(get_current_user)):
    if monitor_id in active_monitors:
        if active_monitors[monitor_id].get("user_id") != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to stop this monitor")
        
        delete_monitor(monitor_id, user_id)
        del active_monitors[monitor_id]
        return {"message": "Monitor stopped successfully"}
    raise HTTPException(status_code=404, detail="Monitor not found")

@router.get("/status")
async def get_all_monitors():
    return {"monitors": active_monitors}

@router.get("/status/{monitor_id}")
async def get_monitor_status(monitor_id: str):
    if monitor_id in active_monitors:
        return active_monitors[monitor_id]
    raise HTTPException(status_code=404, detail="Monitor not found")
