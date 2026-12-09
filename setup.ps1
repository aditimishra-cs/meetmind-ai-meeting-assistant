# MeetMind setup for Windows PowerShell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Created .env. Add your Groq API key to it before running MeetMind."
}
.\.venv\Scripts\python.exe -m streamlit run app.py
