import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect("alerts.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            alert_message TEXT,
            source_ips TEXT,
            protocol TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_alert(alert_message, df):
    conn = sqlite3.connect("alerts.db")
    cursor = conn.cursor()
    timestamp = str(datetime.now())
    sources = ",".join(df['source'].unique().tolist()[:5]) if 'source' in df.columns else ""
    protocol = ",".join(df['protocol'].unique().tolist()[:5]) if 'protocol' in df.columns else ""
    cursor.execute("INSERT INTO alerts (timestamp, alert_message, source_ips, protocol) VALUES (?, ?, ?, ?)",
                   (timestamp, alert_message, sources, protocol))
    conn.commit()
    conn.close()

def get_alerts(filter_protocol=None, filter_country=None, start_date=None, end_date=None):
    conn = sqlite3.connect("alerts.db")
    cursor = conn.cursor()
    query = "SELECT timestamp, alert_message, source_ips, protocol FROM alerts WHERE 1=1"
    params = []
    if filter_protocol:
        query += " AND protocol LIKE ?"
        params.append(f"%{filter_protocol}%")
    if filter_country:
        query += " AND alert_message LIKE ?"
        params.append(f"%{filter_country}%")
    if start_date:
        query += " AND timestamp >= ?"
        params.append(start_date)
    if end_date:
        query += " AND timestamp <= ?"
        params.append(end_date)
    query += " ORDER BY id DESC LIMIT 50"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows

def export_alerts(filename="alerts_export.xlsx"):
    import pandas as pd
    rows = get_alerts()
    if not rows:
        return False
    df = pd.DataFrame(rows, columns=["timestamp", "alert_message", "source_ips", "protocol"])
    df.to_excel(filename, index=False)
    return True
