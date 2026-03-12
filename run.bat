@echo off
REM Launch Streamlit App
REM Start the insurance intelligent Q&A assistant

venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.address localhost --server.headless true
pause
