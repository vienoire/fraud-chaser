@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv
echo Kutuphaneler kontrol ediliyor, ilk seferde birkac dakika surebilir...
.venv\Scripts\python -m pip install -q --disable-pip-version-check -r requirements.txt
.venv\Scripts\python -m degerlendirme.calistir %*
pause
