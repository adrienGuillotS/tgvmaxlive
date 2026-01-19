import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
import os
from typing import List, Dict

def send_email_notification(recipient_email: str, trains: List[Dict]):
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    
    if not sender_email or not sender_password:
        print("Email credentials not configured")
        return
    
    message = MIMEMultipart("alternative")
    message["Subject"] = f"🚄 {len(trains)} train(s) disponible(s) !"
    message["From"] = sender_email
    message["To"] = recipient_email
    
    train_list = "\n".join([
        f"- Train {train['num']}: {train['orig']} → {train['dest']} "
        f"(Départ: {train['dep']}, Arrivée: {train['arr']}, Places: {train['count']})"
        for train in trains
    ])
    
    text = f"""
Bonjour,

Des trains sont disponibles pour votre recherche !

{train_list}

Réservez vite sur https://www.maxjeune-tgvinoui.sncf

Bonne journée !
    """
    
    html = f"""
<html>
  <body style="font-family: Arial, sans-serif;">
    <h2 style="color: #667eea;">🚄 Trains disponibles !</h2>
    <p>Des trains sont disponibles pour votre recherche :</p>
    <ul>
      {''.join([f"<li><strong>Train {train['num']}</strong>: {train['orig']} → {train['dest']}<br>Départ: {train['dep']}, Arrivée: {train['arr']}, Places: {train['count']}</li>" for train in trains])}
    </ul>
    <p><a href="https://www.maxjeune-tgvinoui.sncf" style="background-color: #667eea; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Réserver maintenant</a></p>
  </body>
</html>
    """
    
    part1 = MIMEText(text, "plain")
    part2 = MIMEText(html, "html")
    
    message.attach(part1)
    message.attach(part2)
    
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        print(f"Email sent to {recipient_email}")
    except Exception as e:
        print(f"Error sending email: {e}")

def send_sms_notification(phone_number: str, trains: List[Dict]):
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_phone = os.getenv("TWILIO_PHONE_NUMBER")
    
    if not account_sid or not auth_token or not twilio_phone:
        print("Twilio credentials not configured")
        return
    
    train_info = trains[0] if trains else {}
    message_body = (
        f"🚄 {len(trains)} train(s) disponible(s) ! "
        f"Train {train_info.get('num', '')}: {train_info.get('orig', '')} → {train_info.get('dest', '')} "
        f"à {train_info.get('dep', '')}. Réservez sur maxjeune-tgvinoui.sncf"
    )
    
    try:
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=twilio_phone,
            to=phone_number
        )
        print(f"SMS sent to {phone_number}: {message.sid}")
    except Exception as e:
        print(f"Error sending SMS: {e}")
