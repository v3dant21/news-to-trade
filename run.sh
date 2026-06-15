#!/bin/bash
echo "Setting up virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "Installing backend dependencies..."
pip install -r requirements.txt

echo "Starting FastAPI backend in the background..."
uvicorn backend.main:app --reload &
BACKEND_PID=$!

sleep 3 # Wait for backend to start

echo "Starting React frontend..."
cd frontend
npm run dev &
FRONTEND_PID=$!

# Wait for either to exit (or ctrl-c)
wait -n

# Cleanup
kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
