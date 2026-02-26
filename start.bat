@echo off
echo 🚀 Starting SourceTrust Application...
echo.
echo 📝 Step 1: Starting Flask Backend (Port 5000)
cd /d "c:\Users\hp\OneDrive\Desktop\MCA-SourceTrust"
echo 📊 Health check: http://localhost:5000/health
echo 🌐 API endpoints: /predict, /analyze, /source_score, /compare
start "Flask Backend" cmd /k "python app.py"

echo ⏳ Waiting for Flask server to start...
timeout /t 3 /nobreak >nul

echo 🌐 Step 2: Starting React Frontend (Port 3000)
cd frontend
start "React Frontend" cmd /k "npm start"

echo.
echo ✅ SourceTrust Application Starting...
echo 📊 Backend: http://localhost:5000
echo 🖥️  Frontend: http://localhost:3000
echo.
echo 🎯 Both services are starting in separate windows...
echo 💡 Close this window - services will continue running
pause
