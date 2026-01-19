import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "sender_email": os.getenv("SENDER_EMAIL"),
    "sender_password": os.getenv("SENDER_PASSWORD"),
    "recipient_email": os.getenv("RECIPIENT_EMAIL")
}

API_CONFIG = {
    "url": "https://www.maxjeune-tgvinoui.sncf/api/public/refdata/search-freeplaces-proposals",
    "params": {
        "destination": os.getenv("DESTINATION", "FRPNO"),
        "origin": os.getenv("ORIGIN", "FRXBF"),
        "departureDateTime": os.getenv("DEPARTURE_DATETIME", "2026-01-18T01:00:00.000Z")
    },
    "check_interval_seconds": int(os.getenv("CHECK_INTERVAL_SECONDS", "180"))
}

USER_CONFIG = {
    "time_start": os.getenv("TIME_START", "08:00"),
    "time_end": os.getenv("TIME_END", "20:00")
}
