# Deploy Network Dashboard

## Option 1: Streamlit Community Cloud (recommended, free)

1. **Push your app to GitHub**
   - Create a repo (e.g. `network-dashboard`).
   - Do **not** commit `alerts.db`, `alerts_export.xlsx`, or `.streamlit/secrets.toml` (they are in `.gitignore`).
   - Optional: Add `GeoLite2-City.mmdb` to the repo for geo lookup, or omit it (app will show "Unknown" for country).

2. **Deploy on Streamlit Community Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io).
   - Sign in with GitHub.
   - Click **"New app"**.
   - Choose your repo, branch (e.g. `main`), and set **Main file path** to `dashboard.py`.
   - Click **Deploy**. The app will use **demo data** (packet capture is not available in the cloud).

3. **Optional: Python version**
   - In the app settings, set Python version to 3.11 or 3.12 if needed.

---

## Option 2: Run locally with full features

```bash
cd network-dashboard
pip install -r requirements.txt
pip install -r requirements-local.txt   # for packet capture (optional)
python -m streamlit run dashboard.py
```

Then open http://localhost:8501. Use **"Use demo data"** if you don’t have admin rights for capture.

---

## Notes

- **Cloud**: Packet capture is disabled; the app runs in demo mode only.
- **GeoLite2-City.mmdb**: Download from MaxMind (free signup) and add to the repo if you want geo lookup in the deployed app.
