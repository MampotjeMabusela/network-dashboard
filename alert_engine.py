import requests
import smtplib
import pandas as pd
from email.mime.text import MIMEText
from datetime import datetime
from db_manager import save_alert

ALERT_RULES = {
    "packet_threshold": 500,
    "blacklisted_countries": ["Russia", "North Korea", "Iran"],
    "suspicious_protocols": ["ICMP"]
}

SLACK_WEBHOOK_URL = "https://hooks.slack.com/services/XXXX/YYYY/ZZZZ"

def send_email_alert(subject, body, recipient="your_email@example.com"):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = "alert-system@example.com"
    msg["To"] = recipient
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login("your_email@example.com", "your_app_password")
            server.send_message(msg)
    except Exception as e:
        print(f"Email alert failed: {e}")

def send_slack_alert(message):
    payload = {"text": message}
    try:
        requests.post(SLACK_WEBHOOK_URL, json=payload)
    except Exception as e:
        print(f"Slack alert failed: {e}")

def check_alerts(df):
    alerts = []
    if df is None or len(df) == 0 or 'timestamp' not in df.columns:
        return alerts
    ts = pd.to_datetime(df['timestamp'])
    df_grouped = df.groupby(ts.dt.floor('s')).size()
    if len(df_grouped) > 0 and df_grouped.max() > ALERT_RULES["packet_threshold"]:
        alerts.append(f"High traffic detected: {df_grouped.max()} packets/sec")
    if 'country' in df.columns:
        flagged = df[df['country'].isin(ALERT_RULES["blacklisted_countries"])]
        if len(flagged) > 0:
            alerts.append(f"Traffic from blacklisted countries: {flagged['country'].unique().tolist()}")
    suspicious = df[df['protocol'].isin(ALERT_RULES["suspicious_protocols"])]
    if len(suspicious) > 0:
        alerts.append(f"Suspicious protocol activity detected: {ALERT_RULES['suspicious_protocols']}")
    return alerts

def handle_alerts(alerts, df):
    for alert in alerts:
        send_email_alert("Network Alert", alert)
        send_slack_alert(alert)
        save_alert(alert, df)
