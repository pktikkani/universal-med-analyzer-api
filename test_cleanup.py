#!/usr/bin/env python3
"""Test script to verify model cleanup actually frees memory."""

import psutil
import time
import gc
import torch
from app.services.model_manager import model_manager

def get_memory_gb():
    """Get current process memory in GB."""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024 / 1024

def main():
    print("=" * 60)
    print("Model Cleanup Test")
    print("=" * 60)

    # Initial memory
    gc.collect()
    torch.mps.empty_cache()
    time.sleep(1)
    initial_memory = get_memory_gb()
    print(f"\n1. Initial memory: {initial_memory:.2f} GB")

    # Pre-load core models
    print("\n2. Pre-loading 6 core models...")
    model_manager.preload_core_models()
    time.sleep(2)
    loaded_memory = get_memory_gb()
    memory_used = loaded_memory - initial_memory
    print(f"   Memory after loading: {loaded_memory:.2f} GB")
    print(f"   Memory used by models: {memory_used:.2f} GB (~{memory_used * 1024:.0f} MB)")

    # Show loaded models
    print(f"\n3. Loaded models: {len(model_manager.get_loaded_models())}")
    for key in model_manager.get_loaded_models():
        info = model_manager.get_model_info(key)
        print(f"   - {info['display_name']}")

    # Run cleanup
    print("\n4. Running cleanup...")
    model_manager.cleanup()
    time.sleep(2)

    # Force cleanup again
    gc.collect()
    torch.mps.empty_cache()
    time.sleep(1)

    # Final memory
    final_memory = get_memory_gb()
    memory_freed = loaded_memory - final_memory
    print(f"\n5. Final memory: {final_memory:.2f} GB")
    print(f"   Memory freed: {memory_freed:.2f} GB (~{memory_freed * 1024:.0f} MB)")
    print(f"   Recovery rate: {(memory_freed / memory_used * 100):.1f}%")

    print("\n" + "=" * 60)
    if memory_freed > (memory_used * 0.8):  # 80% recovery is good
        print("✅ SUCCESS: Models properly unloaded from memory!")
        print(f"   {memory_freed:.2f} GB of {memory_used:.2f} GB freed")
    elif memory_freed > (memory_used * 0.5):  # 50-80% recovery
        print("⚠️  PARTIAL: Some memory freed but not all")
        print(f"   Only {memory_freed:.2f} GB of {memory_used:.2f} GB freed")
    else:
        print("❌ FAILED: Models not properly unloaded!")
        print(f"   Only {memory_freed:.2f} GB of {memory_used:.2f} GB freed")
    print("=" * 60)

if __name__ == "__main__":
    main()
