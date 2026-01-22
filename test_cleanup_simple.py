#!/usr/bin/env python3
"""Simple test to verify model cleanup frees memory."""

import psutil
import time
import gc
import torch
from app.services.model_manager import ModelManager

def get_memory_gb():
    """Get current process memory in GB."""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024 / 1024

def main():
    print("=" * 60)
    print("Simple Model Cleanup Test")
    print("=" * 60)

    # Create fresh model manager
    manager = ModelManager()

    # Initial memory
    gc.collect()
    torch.mps.empty_cache()
    time.sleep(1)
    initial_memory = get_memory_gb()
    print(f"\n1. Initial memory: {initial_memory:.2f} GB")

    # Load ONE model
    print("\n2. Loading disease detection model...")
    manager._load_model("disease")
    time.sleep(1)
    loaded_memory = get_memory_gb()
    memory_used = loaded_memory - initial_memory
    print(f"   Memory after loading: {loaded_memory:.2f} GB")
    print(f"   Memory used: {memory_used:.2f} GB (~{memory_used * 1024:.0f} MB)")

    # Run cleanup
    print("\n3. Running cleanup...")
    manager.cleanup()
    time.sleep(1)

    # Force cleanup multiple times
    for i in range(3):
        gc.collect()
        torch.mps.empty_cache()
        time.sleep(0.5)
        print(f"   Memory after cleanup round {i+1}: {get_memory_gb():.2f} GB")

    # Final memory
    final_memory = get_memory_gb()
    memory_freed = loaded_memory - final_memory
    print(f"\n4. Final memory: {final_memory:.2f} GB")
    print(f"   Memory freed: {memory_freed:.2f} GB (~{memory_freed * 1024:.0f} MB)")

    if memory_used > 0:
        recovery_pct = (memory_freed / memory_used * 100)
        print(f"   Recovery rate: {recovery_pct:.1f}%")

        print("\n" + "=" * 60)
        if recovery_pct > 80:
            print("✅ SUCCESS: Model properly unloaded!")
        elif recovery_pct > 50:
            print("⚠️  PARTIAL: Some memory freed")
        else:
            print("❌ FAILED: Model not properly unloaded")
        print("=" * 60)

if __name__ == "__main__":
    main()
