@echo off
echo 🧪 TEST API TRACK-C AVEC CURL
echo ================================

echo.
echo 1️⃣ Test endpoint /health
curl -s http://localhost:8000/health
echo.

echo.
echo 2️⃣ Test endpoint /simulate
curl -X POST http://localhost:8000/simulate ^
  -H "Content-Type: application/json" ^
  -d "{\"duration\": 12, \"budget\": 50000, \"risk_level\": \"medium\"}"
echo.

echo.
echo 3️⃣ Test validation - Budget invalide
curl -X POST http://localhost:8000/simulate ^
  -H "Content-Type: application/json" ^
  -d "{\"duration\": 12, \"budget\": 500, \"risk_level\": \"medium\"}"
echo.

echo.
echo ✅ Tests terminés!
pause
