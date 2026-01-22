#!/usr/bin/env python3
"""Test full API lifecycle with memory monitoring."""

import subprocess
import time
import psutil
import signal
import sys

def get_process_memory_gb(pid):
    """Get memory usage of a process in GB."""
    try:
        process = psutil.Process(pid)
        return process.memory_info().rss / 1024 / 1024 / 1024
    except:
        return None

def main():
    print("=" * 60)
    print("Full API Lifecycle Memory Test")
    print("=" * 60)

    # Start API
    print("\n1. Starting API...")
    process = subprocess.Popen(
        ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    pid = process.pid
    print(f"   API started with PID: {pid}")

    # Monitor memory during startup
    print("\n2. Monitoring memory during startup...")
    for i in range(30):
        mem = get_process_memory_gb(pid)
        if mem:
            print(f"   [{i+1:2d}s] Memory: {mem:.2f} GB", end='\r')
            time.sleep(1)

    final_memory = get_process_memory_gb(pid)
    print(f"\n   Final memory after startup: {final_memory:.2f} GB")

    # Shutdown
    print("\n3. Sending shutdown signal (SIGINT)...")
    process.send_signal(signal.SIGINT)

    # Monitor memory during shutdown
    print("   Monitoring memory during shutdown...")
    time.sleep(3)

    # Check if terminated
    try:
        process.wait(timeout=5)
        print("   ✅ Process terminated cleanly")
    except subprocess.TimeoutExpired:
        print("   ⚠️  Process did not terminate, force killing...")
        process.kill()

    # Check memory freed
    mem_after = get_process_memory_gb(pid)
    if mem_after is None:
        print(f"\n4. Process fully terminated")
        print(f"   Memory freed: ~{final_memory:.2f} GB")
    else:
        print(f"\n4. Process still in memory: {mem_after:.2f} GB")

    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
