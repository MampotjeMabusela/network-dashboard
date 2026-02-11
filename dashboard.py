import streamlit as st
import plotly.express as px
import pandas as pd
from anomaly_detector import AnomalyDetector, get_features
from alert_engine import check_alerts, handle_alerts
from db_manager import init_db, get_alerts, export_alerts

try:
    from packet_processor import start_packet_capture
except ImportError:
    start_packet_capture = None  # e.g. on cloud where scapy may be unavailable

from geo_locator import GeoLocator

# Initialize DB
init_db()

def get_demo_data():
    """Generate demo data so the app works without packet capture (e.g. on Windows without admin)."""
    import random
    from datetime import datetime, timedelta
    base = datetime.now()
    rows = []
    for i in range(200):
        rows.append({
            'timestamp': base - timedelta(seconds=i),
            'source': f"192.168.1.{random.randint(1, 20)}",
            'destination': f"10.0.0.{random.randint(1, 5)}",
            'protocol': random.choice(['TCP', 'UDP', 'ICMP']),
            'size': random.randint(40, 1500),
            'time_relative': float(i),
        })
    return pd.DataFrame(rows)

def create_visualizations(df):
    if df is None or len(df) == 0:
        st.info("No packet data yet. Start capture or use demo data.")
        return
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    protocol_counts = df['protocol'].value_counts()
    st.plotly_chart(px.pie(values=protocol_counts.values, names=protocol_counts.index, title="Protocol Distribution"), width='stretch')
    df_grouped = df.groupby(df['timestamp'].dt.floor('s')).size()
    st.plotly_chart(px.line(x=df_grouped.index.astype(str), y=df_grouped.values, title="Packets per Second"), width='stretch')
    top_sources = df['source'].value_counts().head(10)
    st.plotly_chart(px.bar(x=top_sources.index, y=top_sources.values, title="Top 10 Source IPs", labels={'x': 'Source IP', 'y': 'Count'}), width='stretch')

def main():
    st.set_page_config(page_title="Network Dashboard", page_icon="📡", layout="wide")
    st.title("📡 Network Dashboard")

    capture_available = start_packet_capture is not None
    use_demo = st.sidebar.checkbox(
        "Use demo data (no capture)",
        value=True,
        help="Use sample data so the app works without admin rights or packet capture.",
        disabled=not capture_available,
    )
    if not capture_available:
        use_demo = True  # Force demo when capture not available (e.g. deployed app)
    if use_demo:
        df = get_demo_data()
        if 'processor' not in st.session_state:
            st.session_state.processor = None
    else:
        if 'processor' not in st.session_state:
            try:
                st.session_state.processor = start_packet_capture()
                st.sidebar.success("Packet capture started.")
            except Exception as e:
                st.sidebar.error(f"Capture failed (try demo mode): {e}")
                st.session_state.processor = None
        processor = st.session_state.processor
        df = processor.get_dataframe() if processor else pd.DataFrame()

    if df is not None and len(df) > 0:
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        try:
            locator = GeoLocator()
            def lookup(row):
                try:
                    loc = locator.get_location(row['source'])
                    return loc.get('country') or 'Unknown'
                except Exception:
                    return 'Unknown'
            df['country'] = df.apply(lookup, axis=1)
        except Exception:
            df['country'] = 'Unknown'

        st.subheader("Packet data")
        st.dataframe(df.tail(100), width='stretch')

        create_visualizations(df)

        features = get_features(df)
        detector = AnomalyDetector()
        if len(features) > 0:
            anomalies = detector.fit_predict(features)
            df_anom = df.copy()
            df_anom['anomaly'] = anomalies
            st.subheader("Anomaly detection")
            st.dataframe(df_anom[df_anom['anomaly'] == -1].tail(20), width='stretch')

        alerts = check_alerts(df)
        if alerts:
            handle_alerts(alerts, df)
            for a in alerts:
                st.warning(a)

    st.sidebar.subheader("Alerts history")
    filter_protocol = st.sidebar.text_input("Filter by protocol", "")
    rows = get_alerts(filter_protocol=filter_protocol or None)
    for r in rows:
        st.sidebar.caption(f"{r[0]} | {r[1][:50]}...")

    if st.sidebar.button("Export alerts"):
        if export_alerts():
            st.sidebar.success("Exported to alerts_export.xlsx")
        else:
            st.sidebar.info("No alerts to export.")

    if not use_demo and (df is None or len(df) == 0):
        st.info("Waiting for packets... Start capture and ensure you have permission, or enable **Use demo data** in the sidebar.")

if __name__ == "__main__":
    main()
