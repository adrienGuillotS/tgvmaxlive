import asyncio
from typing import Dict
from datetime import datetime
from services.sncf_service import search_trains, filter_trains_by_time
from services.notification_service import send_email_notification, send_sms_notification

async def run_monitor_task(monitor_id: str, config: Dict, active_monitors: Dict):
    notified = False
    
    while monitor_id in active_monitors and active_monitors[monitor_id].get("status") == "active":
        for date in config.get('dates', []):
            result = search_trains(
                config.get('origin'),
                config.get('destination'),
                date
            )
            
            if result.get('success'):
                proposals = result.get('data', [])
                filtered = filter_trains_by_time(
                    proposals, 
                    config.get('time_start', '08:00'),
                    config.get('time_end', '20:00')
                )
                
                if filtered and not notified:
                    notification_type = config.get('notification_type')
                    
                    if notification_type == "email" and config.get('email'):
                        send_email_notification(config['email'], filtered)
                    elif notification_type == "sms" and config.get('phone'):
                        send_sms_notification(config['phone'], filtered)
                    elif notification_type == "both":
                        if config.get('email'):
                            send_email_notification(config['email'], filtered)
                        if config.get('phone'):
                            send_sms_notification(config['phone'], filtered)
                    
                    notified = True
                    active_monitors[monitor_id]["last_notification"] = datetime.now().isoformat()
                    active_monitors[monitor_id]["found_trains"] = len(filtered)
                elif not filtered:
                    notified = False
        
        await asyncio.sleep(config.get('check_interval', 180))
