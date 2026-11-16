@echo off
call .venv\Scripts\activate.bat
start "Procurement API" cmd /k "uvicorn app.main:app --host 127.0.0.1 --port 8000"
streamlit run app/dashboard.py
