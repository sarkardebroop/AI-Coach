# run_streamlit.ps1
if (Test-Path .\venv\Scripts\Activate.ps1) {
    . .\venv\Scripts\Activate.ps1
} else {
    Write-Host "No venv detected. Activate your venv first."
}
.\venv\Scripts\streamlit.exe run src\ui\streamlit_app.py
