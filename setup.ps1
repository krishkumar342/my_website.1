# setup.ps1 - one-time setup on Windows
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
.\download_models.ps1
python -m database.database
Write-Host "Setup finished. Start the app with:  python app.py"
