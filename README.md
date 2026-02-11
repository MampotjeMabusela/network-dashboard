# 📡 Network Dashboard

A Streamlit-based network monitoring dashboard that visualizes packet data, detects anomalies, and raises alerts. Use demo data in the browser or run local packet capture when you have the right permissions.

## Features

- **Packet visualization** – Protocol distribution, packets per second, and top source IPs
- **Anomaly detection** – Isolation Forest model to flag unusual traffic
- **Alerting** – Configurable rules (traffic threshold, blacklisted countries, suspicious protocols) with email and Slack hooks
- **Geo lookup** – Optional country/city from IP via GeoLite2 (when `GeoLite2-City.mmdb` is present)
- **Alerts history** – SQLite-backed log with filter and Excel export
- **Demo mode** – Works without packet capture (e.g. on Windows or in the cloud)

## Tech stack

- **Streamlit** – Web UI  
- **Pandas** – Data handling  
- **Plotly** – Charts  
- **Scikit-learn** – Anomaly detection (Isolation Forest)  
- **Scapy** – Packet capture (optional, local only)  
- **GeoIP2** – IP geolocation (optional)  
- **SQLite** – Alerts storage  

## Quick start

### Local run

```bash
git clone https://github.com/MampotjeMabusela/network-dashboard.git
cd network-dashboard
pip install -r requirements.txt
```

For **packet capture** (optional, requires admin on some systems):

```bash
pip install -r requirements-local.txt
```

Start the app:

```bash
python -m streamlit run dashboard.py
```

Open **http://localhost:8501**. Use **"Use demo data (no capture)"** in the sidebar if you’re not capturing live traffic.

### Deploy to Streamlit Community Cloud

1. Fork or use this repo on GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub.
3. **New app** → choose `MampotjeMabusela/network-dashboard`, branch `main`, main file **`dashboard.py`** → **Deploy**.

The deployed app runs in **demo mode** (no live capture). See [DEPLOY.md](DEPLOY.md) for more options and details.

## Project structure

```
network-dashboard/
├── dashboard.py       # Streamlit app entry point
├── packet_processor.py # Packet capture (Scapy)
├── anomaly_detector.py # Isolation Forest features & model
├── alert_engine.py    # Alert rules, email, Slack
├── geo_locator.py     # GeoIP lookup
├── db_manager.py      # SQLite alerts & export
├── requirements.txt  # Core dependencies (cloud-safe)
├── requirements-local.txt  # Scapy for local capture
├── DEPLOY.md          # Deployment guide
└── README.md
```

## Configuration

- **Alerts** – Edit `ALERT_RULES` and Slack/email settings in `alert_engine.py`.
- **GeoIP** – Place `GeoLite2-City.mmdb` in the project root (from [MaxMind](https://www.maxmind.com/en/geolite2/signup)) for country/city lookup.

## License

MIT
