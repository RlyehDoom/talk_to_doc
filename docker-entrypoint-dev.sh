#!/bin/bash
# Development entrypoint script
# Runs both backend and frontend in development mode with hot reload

set -e

echo "========================================="
echo "Starting Talk to Doc Development Server"
echo "========================================="

# Start frontend dev server in background
echo "Starting Vite dev server on port 3000..."
cd /app/web/frontend
npm run dev -- --host &
VITE_PID=$!

# Go back to app root
cd /app

# Wait a bit for Vite to start
sleep 3

echo "Starting FastAPI server on port 8082..."
# Start backend with reload
python -m uvicorn web.api.main:app --host 0.0.0.0 --port 8082 --reload &
UVICORN_PID=$!

echo "========================================="
echo "Development servers started!"
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8082"
echo "========================================="

# Wait for both processes
wait $VITE_PID $UVICORN_PID
