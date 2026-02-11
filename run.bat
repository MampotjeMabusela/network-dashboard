@echo off
cd /d "%~dp0"
echo Starting Network Dashboard...
echo Open http://localhost:8501 in your browser.
python -m streamlit run dashboard.py
pause
