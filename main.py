import requests
import json
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import EMAIL_CONFIG, API_CONFIG, USER_CONFIG

headers = {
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

cookies = {
    "didomi_token": "eyJ1c2VyX2lkIjoiMTliYzIyNTAtNjkxOS02NTQ3LWIzYTItZmQ3NGE2MGE5MzFiIiwiY3JlYXRlZCI6IjIwMjYtMDEtMTVUMTQ6NTI6NDUuMDczWiIsInVwZGF0ZWQiOiIyMDI2LTAxLTE1VDE0OjUyOjQ2LjUyOVoiLCJ2ZW5kb3JzIjp7ImVuYWJsZWQiOlsiYzptaWQiLCJjOmRhdGFkb2ciXX0sInB1cnBvc2VzIjp7ImVuYWJsZWQiOlsibW9uaXRvcmluZyIsImFuYWx5dGljcyJdfSwidmVyc2lvbiI6Mn0=",
    "euconsent-v2": "CQeEcwAQeEcwAAHABBENCNFgAAAAAAAAAAAAAAAXsgKgA4AGaAZ8BKoDtgHcgPPAgoBGkCRAElAJRgUWAo4BTUCrIFYAK-gWrAt4BewAAAAA.YAAAAAAAAAAA",
    "datadome": "TwJnqLd5yifmwaIed41LwOSwLyZw15TrGazTd83FIuvYEQEKSm13QmS3AYEbIgEYvGFwWAGeYQn5uN51seHCsdHMrV7HdeA2f~J1GFsa1tWeOUQWjPyhwT0ml31DZR6n",
    "_dd_s": "aid=3b1cbf73-adf0-40cd-833e-1cdf3492c25e&rum=0&expire=1768490715410"
}

def send_email(proposals):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = EMAIL_CONFIG['recipient_email']
        msg['Subject'] = f"🚄 Places disponibles SNCF Max Jeune - {len(proposals)} trains trouvés"
        
        body = "Des places sont disponibles !\n\n"
        for proposal in proposals:
            body += f"Train {proposal['num']} - {proposal['type']}\n"
            body += f"  Départ: {proposal['dep']} de {proposal['orig']}\n"
            body += f"  Arrivée: {proposal['arr']} à {proposal['dest']}\n"
            body += f"  Places disponibles: {proposal['count']}\n\n"
        
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        server.send_message(msg)
        server.quit()
        
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Email envoyé avec succès")
        return True
    except Exception as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Erreur lors de l'envoi de l'email: {e}")
        return False

def check_availability():
    try:
        response = requests.get(
            API_CONFIG['url'],
            params=API_CONFIG['params'],
            headers=headers,
            cookies=cookies
        )
        
        if response.status_code == 200:
            data = response.json()
            proposals = data.get('proposals', [])
            
            with open("response.json", "w") as f:
                json.dump(data, f, indent=2)
            
            return proposals
        else:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Erreur API: Status {response.status_code}")
            return None
    except Exception as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Erreur lors de la requête: {e}")
        return None

def is_available(proposals):
    filtered_proposals = []
    for proposal in proposals:
        date = datetime.strptime(proposal['dep'], '%Y-%m-%dT%H:%M')
        start_time = datetime.strptime(USER_CONFIG['time_start'], '%H:%M').time()
        end_time = datetime.strptime(USER_CONFIG['time_end'], '%H:%M').time()
        
        if start_time <= date.time() <= end_time:
            filtered_proposals.append(proposal)
    return filtered_proposals

def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Démarrage du monitoring SNCF Max Jeune")
    print(f"Vérification toutes les {API_CONFIG['check_interval_seconds']} secondes")
    print(f"Trajet: {API_CONFIG['params']['origin']} -> {API_CONFIG['params']['destination']}")
    print(f"Date: {API_CONFIG['params']['departureDateTime']}")
    print("-" * 60)
    
    email_sent = False
    
    while True:
        available_proposals = check_availability()
        proposals = is_available(available_proposals)
        
        if proposals is not None:
            if len(proposals) > 0:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✅ {len(proposals)} train(s) disponible(s)")

                
                if not email_sent:
                    if send_email(proposals):
                        email_sent = True
                else:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Email déjà envoyé, pas de nouvel envoi")
            else:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ❌ Aucune place disponible")
                email_sent = False
        
        time.sleep(API_CONFIG['check_interval_seconds'])

if __name__ == "__main__":
    main()
    
