#!/bin/bash
# Test full API lifecycle: startup, load models, shutdown

echo "========================================="
echo "Full API Lifecycle Test"
echo "========================================="

# Start API in background
echo -e "\n1. Starting API..."
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!

echo "   API started with PID: $API_PID"
echo "   Waiting 30 seconds for models to pre-load..."
sleep 30

# Check memory
echo -e "\n2. Checking memory usage after startup..."
ps -p $API_PID -o rss= | awk '{printf "   Memory: %.2f GB\n", $1/1024/1024}'

# Test health endpoint
echo -e "\n3. Testing health endpoint..."
curl -s http://localhost:8000/health | python3 -m json.tool

# Shutdown
echo -e "\n4. Shutting down API (Ctrl+C)..."
kill -INT $API_PID

echo "   Waiting for cleanup..."
sleep 5

echo -e "\n5. Checking if process still exists..."
if ps -p $API_PID > /dev/null 2>&1; then
    echo "   ⚠️  Process still running, force killing..."
    kill -9 $API_PID
else
    echo "   ✅ Process terminated cleanly"
fi

echo -e "\n========================================="
echo "Test complete!"
echo "========================================="
