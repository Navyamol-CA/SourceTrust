#!/bin/bash

echo "🚀 Starting SourceTrust Application..."
echo ""
echo "📝 Step 1: Starting Flask Backend (Port 5000)"
echo "📊 Health check: http://localhost:5000/health"
echo "🌐 API endpoints: /predict, /analyze, /source_score, /compare"
cd "$(dirname "$0")"
python app.py &
FLASK_PID=$!

echo "⏳ Waiting for Flask server to start..."
sleep 3

echo "🌐 Step 2: Starting React Frontend (Port 3000)"
cd frontend
npm start &
REACT_PID=$!

echo ""
echo "✅ SourceTrust Application Started..."
echo "📊 Backend: http://localhost:5000"
echo "🖥️  Frontend: http://localhost:3000"
echo ""
echo "🎯 Both services are running..."
echo "💡 Press Ctrl+C to stop all services"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $FLASK_PID 2>/dev/null
    kill $REACT_PID 2>/dev/null
    echo "✅ All services stopped"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for processes
wait
