@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto paket
py -3.12 -m venv .venv 2>nul
if exist ".venv\Scripts\python.exe" goto paket
py -3 -m venv .venv 2>nul
if exist ".venv\Scripts\python.exe" goto paket
python -m venv .venv
if not exist ".venv\Scripts\python.exe" goto gagal
:paket
".venv\Scripts\python.exe" -c "import streamlit, plotly, pandas" 2>nul
if not errorlevel 1 goto buka
echo Menginstal paket untuk aplikasi ini. Internet diperlukan saat instalasi pertama.
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto gagal
:buka
echo Buka http://127.0.0.1:8501 jika peramban tidak terbuka otomatis.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501 --browser.serverAddress=127.0.0.1
if errorlevel 1 goto gagal
exit /b 0
:gagal
echo Aplikasi belum dapat dijalankan. Periksa pesan di atas dan BACA_DULU.txt.
echo Gunakan Python 3.12 dan pastikan seluruh berkas ZIP sudah diekstrak.
pause
exit /b 1
