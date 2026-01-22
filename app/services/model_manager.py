"""Model manager with intelligent loading for M4 Max (MPS device)."""

import logging
import time
import psutil
import torch
import gc
import ctypes
import platform
from typing import Any
from openmed import analyze_text, ModelLoader

from ..config import settings

logger = logging.getLogger(__name__)


def force_memory_release():
    """
    Force macOS to release memory back to the OS.

    On macOS, the system allocator may hold onto freed memory for performance.
    This function uses ctypes to call malloc_zone_pressure_relief to force release.

    Reference: https://mjunya.com/en/posts/2025-01-27-hf-torch-clear-memory/
    """
    if platform.system() == "Darwin":  # macOS
        try:
            libc = ctypes.CDLL("libc.dylib")
            libc.malloc_zone_pressure_relief(0, 0)
            logger.debug("  ✓ Called malloc_zone_pressure_relief (macOS memory release)")
        except Exception as e:
            logger.warning(f"  ⚠ Failed to call malloc_zone_pressure_relief: {e}")


# Model catalog with custom display names (hiding OpenMed branding)
MODEL_CATALOG = {
    # Core Models (Pre-loaded on startup - 6 models)
    "disease": {
        "internal": "OpenMed/OpenMed-NER-DiseaseDetect-SuperClinical-434M",
        "display": "Disease Recognition Model",
        "category": "General Medical",
        "description": "Detects diseases, conditions, and disorders in medical text",
        "is_core": True,
    },
    "pharma": {
        "internal": "OpenMed/OpenMed-NER-PharmaDetect-SuperClinical-434M",
        "display": "Pharmaceutical Identifier",
        "category": "General Medical",
        "description": "Identifies medications, drugs, and pharmaceutical compounds",
        "is_core": True,
    },
    "anatomy": {
        "internal": "OpenMed/OpenMed-NER-AnatomyDetect-ElectraMed-560M",
        "display": "Medical Anatomy Detector",
        "category": "General Medical",
        "description": "Recognizes anatomical structures, organs, and body parts",
        "is_core": True,
    },
    "pathology": {
        "internal": "OpenMed/OpenMed-NER-PathologyDetect-SuperClinical-434M",
        "display": "Pathology Detector",
        "category": "Specialized",
        "description": "Identifies pathological findings and abnormalities",
        "is_core": True,
    },
    "genomic": {
        "internal": "OpenMed/OpenMed-NER-GenomicDetect-SuperClinical-434M",
        "display": "Genomic Entity Extractor",
        "category": "Specialized",
        "description": "Extracts genomic and genetic information",
        "is_core": True,
    },
    "pii": {
        "internal": "OpenMed/OpenMed-PII-SuperClinical-Large-434M-v1",
        "display": "PII Detection System",
        "category": "Privacy",
        "description": "Identifies personally identifiable information for privacy protection",
        "is_core": True,
    },
    # Optional Models (Loaded on-demand - 4 models)
    "protein": {
        "internal": "OpenMed/OpenMed-NER-ProteinDetect-SuperClinical-434M",
        "display": "Protein Identifier",
        "category": "Specialized",
        "description": "Detects proteins and protein-related entities",
        "is_core": False,
    },
    "chemical": {
        "internal": "OpenMed/OpenMed-NER-ChemicalDetect-SuperClinical-434M",
        "display": "Chemical Compound Detector",
        "category": "Specialized",
        "description": "Identifies chemical compounds and substances",
        "is_core": False,
    },
    "oncology": {
        "internal": "OpenMed/OpenMed-NER-OncologyDetect-SuperClinical-434M",
        "display": "Oncology Entity Detector",
        "category": "Specialized",
        "description": "Specialized in cancer-related entities and terminology",
        "is_core": False,
    },
    "species": {
        "internal": "OpenMed/OpenMed-NER-SpeciesDetect-SuperClinical-434M",
        "display": "Species Identifier",
        "category": "Specialized",
        "description": "Identifies species and organism names",
        "is_core": False,
    },
}


class ModelManager:
    """
    Manages OpenMed models with intelligent loading/unloading for M4 Max.

    Features:
    - Pre-loads 6 core models on startup
    - Uses MPS (Metal Performance Shaders) for GPU acceleration
    - Tracks memory usage
    - Lazy loading for optional models
    """

    def __init__(self):
        """Initialize model manager."""
        self.loaded_models: dict[str, Any] = {}
        self.load_times: dict[str, float] = {}

        # Create our own ModelLoader instance to manage models
        self.loader = ModelLoader()

        # Auto-detect or validate device
        self.device = self._detect_device()

        logger.info(f"ModelManager initialized with device: {self.device}")

    def _detect_device(self) -> str:
        """
        Auto-detect the best available device.

        Priority:
        1. CUDA (NVIDIA GPU) - for AWS g5.2xlarge
        2. MPS (Apple Silicon) - for M4 Max
        3. CPU (fallback)

        Returns:
            Device string: "cuda", "mps", or "cpu"
        """
        configured_device = settings.device

        # If user explicitly set a device (not "auto"), validate and use it
        if configured_device != "auto":
            if configured_device == "cuda":
                if torch.cuda.is_available():
                    logger.info(f"✓ Using configured CUDA device: {torch.cuda.get_device_name(0)}")
                    return "cuda"
                else:
                    logger.warning("CUDA configured but not available, falling back to auto-detection")
            elif configured_device == "mps":
                if torch.backends.mps.is_available():
                    logger.info("✓ Using configured MPS device (Metal Performance Shaders)")
                    return "mps"
                else:
                    logger.warning("MPS configured but not available, falling back to auto-detection")
            elif configured_device == "cpu":
                logger.info("✓ Using configured CPU device")
                return "cpu"

        # Auto-detection mode
        if torch.cuda.is_available():
            device_name = torch.cuda.get_device_name(0)
            memory_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
            logger.info(
                f"✓ Auto-detected CUDA device: {device_name} "
                f"({memory_gb:.1f} GB VRAM)"
            )
            return "cuda"
        elif torch.backends.mps.is_available():
            logger.info("✓ Auto-detected MPS device (Metal Performance Shaders)")
            return "mps"
        else:
            logger.info("✓ Using CPU device (no GPU available)")
            return "cpu"

    def _clear_gpu_cache(self):
        """Clear GPU cache based on device type."""
        try:
            if self.device == "cuda":
                torch.cuda.empty_cache()
                logger.info("  ✓ Cleared CUDA cache")
            elif self.device == "mps":
                torch.mps.empty_cache()
                logger.info("  ✓ Cleared MPS cache")
        except Exception as e:
            logger.warning(f"  ⚠ Failed to clear GPU cache: {e}")

    def preload_core_models(self):
        """Pre-load all 6 core models on startup for instant switching."""
        logger.info("🚀 Pre-loading 6 core models for M4 Max...")
        start_time = time.time()

        core_models = [key for key, info in MODEL_CATALOG.items() if info["is_core"]]

        for idx, model_key in enumerate(core_models, 1):
            model_info = MODEL_CATALOG[model_key]
            logger.info(
                f"  [{idx}/6] Loading {model_info['display']} "
                f"({model_info['internal'].split('/')[-1]})..."
            )

            load_start = time.time()
            self._load_model(model_key)
            load_time = time.time() - load_start

            logger.info(
                f"    ✓ Loaded in {load_time:.2f}s "
                f"(Memory: {self.get_memory_usage():.1f} MB)"
            )

        total_time = time.time() - start_time
        memory_mb = self.get_memory_usage()

        logger.info(
            f"\n🎉 All 6 core models loaded successfully!\n"
            f"   Total time: {total_time:.2f}s\n"
            f"   Memory usage: {memory_mb:.1f} MB (~{memory_mb/1024:.2f} GB)\n"
            f"   Device: {self.device.upper()}\n"
        )

        # Run warmup inference to optimize model performance
        self._warmup_models(core_models)

    def _warmup_models(self, model_keys: list[str]):
        """Run test inference on models to optimize performance."""
        logger.info("🔥 Warming up models with test inference...")
        test_text = "Patient presents with hypertension and diabetes mellitus."

        for model_key in model_keys:
            try:
                _ = self.run_inference(model_key, test_text, confidence_threshold=0.8)
                logger.info(f"  ✓ {MODEL_CATALOG[model_key]['display']} warmed up")
            except Exception as e:
                logger.warning(f"  ⚠ Warmup failed for {model_key}: {e}")

        logger.info("🎯 Model warmup complete - ready for production!\n")

    def _load_model(self, model_key: str):
        """Load a specific model into memory."""
        if model_key in self.loaded_models:
            logger.debug(f"Model {model_key} already loaded")
            return

        model_info = MODEL_CATALOG.get(model_key)
        if not model_info:
            raise ValueError(f"Unknown model key: {model_key}")

        # Create a pipeline which loads the model into memory
        # Pipelines are what actually hold the model references
        pipeline = self.loader.create_pipeline(
            model_name=model_info["internal"],
            task="token-classification",
            aggregation_strategy="simple",
            device=self.device
        )

        # Store the pipeline object (which holds model, tokenizer, etc.)
        self.loaded_models[model_key] = {
            "internal_name": model_info["internal"],
            "display_name": model_info["display"],
            "loaded_at": time.time(),
            "pipeline": pipeline,  # Store the pipeline object
        }

    def load_model(self, model_key: str):
        """Load an optional model on-demand."""
        model_info = MODEL_CATALOG.get(model_key)
        if not model_info:
            raise ValueError(f"Unknown model key: {model_key}")

        if model_key in self.loaded_models:
            return {"status": "already_loaded", "model": model_info["display"]}

        logger.info(f"Loading optional model: {model_info['display']}")
        start_time = time.time()
        self._load_model(model_key)
        load_time = time.time() - start_time

        return {
            "status": "loaded",
            "model": model_info["display"],
            "load_time_ms": load_time * 1000,
            "memory_mb": self.get_memory_usage(),
        }

    def unload_model(self, model_key: str):
        """Unload a model from memory."""
        model_info = MODEL_CATALOG.get(model_key)
        if not model_info:
            raise ValueError(f"Unknown model key: {model_key}")

        # Prevent unloading core models
        if model_info["is_core"]:
            raise ValueError(
                f"Cannot unload core model '{model_info['display']}'. "
                "Core models remain loaded for instant access."
            )

        if model_key not in self.loaded_models:
            return {"status": "not_loaded", "model": model_info["display"]}

        memory_before = self.get_memory_usage()

        # Explicitly delete pipeline components before removing from dict
        model_data = self.loaded_models[model_key]
        if "pipeline" in model_data:
            pipeline = model_data["pipeline"]

            # Move to CPU first to free MPS memory (critical step!)
            if hasattr(pipeline, "model"):
                pipeline.model.cpu()  # Move to CPU first
                del pipeline.model
            if hasattr(pipeline, "tokenizer"):
                del pipeline.tokenizer

            del model_data["pipeline"]
            del pipeline

        del self.loaded_models[model_key]
        logger.info(f"Unloaded model: {model_info['display']}")

        # Force garbage collection
        gc.collect()

        # Clear GPU cache based on device type
        self._clear_gpu_cache()

        # Force macOS memory release (only on macOS)
        force_memory_release()

        # Give system time to release
        time.sleep(0.5)

        memory_after = self.get_memory_usage()
        memory_freed = memory_before - memory_after

        return {
            "status": "unloaded",
            "model": model_info["display"],
            "memory_mb": memory_after,
            "memory_freed_mb": memory_freed,
        }

    def run_inference(
        self,
        model_key: str,
        text: str,
        confidence_threshold: float = 0.65
    ) -> dict[str, Any]:
        """
        Run NER inference on text using specified model.

        Args:
            model_key: Model identifier (e.g., 'disease', 'anatomy')
            text: Text to analyze
            confidence_threshold: Minimum confidence score

        Returns:
            Dictionary with entities and metadata
        """
        model_info = MODEL_CATALOG.get(model_key)
        if not model_info:
            raise ValueError(f"Unknown model key: {model_key}")

        # Load model if not already loaded (for optional models)
        if model_key not in self.loaded_models:
            logger.info(f"Lazy loading model: {model_info['display']}")
            self._load_model(model_key)

        # Get our pre-created pipeline
        pipeline = self.loaded_models[model_key]["pipeline"]

        # Run inference using the pipeline directly
        start_time = time.time()
        raw_result = pipeline(text)
        inference_time = (time.time() - start_time) * 1000  # Convert to ms

        # Filter by confidence and convert to our format
        entities = []
        for idx, entity in enumerate(raw_result):
            if entity.get("score", 0) >= confidence_threshold:
                entities.append({
                    "id": len(entities) + 1,
                    "label": str(entity["entity_group"]),
                    "text": str(entity["word"]),
                    "confidence": float(entity["score"]),  # Convert numpy.float32 to Python float
                    "start": int(entity["start"]),
                    "end": int(entity["end"]),
                })

        # Calculate statistics
        entity_types = {}
        confidences = []
        for entity in entities:
            entity_types[entity["label"]] = entity_types.get(entity["label"], 0) + 1
            confidences.append(entity["confidence"])

        statistics = {
            "total_entities": len(entities),
            "entity_types": entity_types,
            "avg_confidence": float(sum(confidences) / len(confidences)) if confidences else 0.0,
            "min_confidence": float(min(confidences)) if confidences else 0.0,
            "max_confidence": float(max(confidences)) if confidences else 0.0,
        }

        return {
            "entities": entities,
            "statistics": statistics,
            "model_used": model_info["display"],
            "model_key": model_key,
            "processing_time_ms": inference_time,
        }

    def get_loaded_models(self) -> list[str]:
        """Get list of currently loaded model keys."""
        return list(self.loaded_models.keys())

    def get_model_info(self, model_key: str) -> dict[str, Any]:
        """Get information about a specific model."""
        model_info = MODEL_CATALOG.get(model_key)
        if not model_info:
            raise ValueError(f"Unknown model key: {model_key}")

        return {
            "key": model_key,
            "display_name": model_info["display"],
            "category": model_info["category"],
            "description": model_info["description"],
            "is_core": model_info["is_core"],
            "is_loaded": model_key in self.loaded_models,
        }

    def get_all_models_info(self) -> list[dict[str, Any]]:
        """Get information about all available models."""
        return [self.get_model_info(key) for key in MODEL_CATALOG.keys()]

    def get_memory_usage(self) -> float:
        """Get current memory usage in MB."""
        process = psutil.Process()
        memory_info = process.memory_info()
        return memory_info.rss / 1024 / 1024  # Convert to MB

    def get_system_memory_stats(self) -> dict[str, Any]:
        """Get detailed system memory statistics."""
        memory = psutil.virtual_memory()
        return {
            "total_ram_gb": memory.total / 1024 / 1024 / 1024,
            "used_ram_gb": memory.used / 1024 / 1024 / 1024,
            "available_ram_gb": memory.available / 1024 / 1024 / 1024,
            "ram_percent": memory.percent,
            "model_memory_mb": self.get_memory_usage(),
            "device": self.device,
        }

    def get_status(self) -> dict[str, Any]:
        """Get current status of all models."""
        return {
            "loaded_models": self.get_loaded_models(),
            "available_models": self.get_all_models_info(),
            "memory_usage_mb": self.get_memory_usage(),
            "device": self.device,
        }

    def cleanup(self):
        """
        Cleanup models and free memory on shutdown.

        This method:
        1. Explicitly deletes model objects (not just metadata)
        2. Clears model references
        3. Forces garbage collection
        4. Clears MPS cache
        """
        logger.info("🧹 Cleaning up models and freeing memory...")

        num_models = len(self.loaded_models)
        memory_before = self.get_memory_usage()

        # Explicitly delete each pipeline object to free GPU/RAM
        for model_key in list(self.loaded_models.keys()):
            model_data = self.loaded_models[model_key]
            logger.debug(f"  Unloading {model_data['display_name']}...")

            # Delete the pipeline object (which holds model, tokenizer, config)
            if "pipeline" in model_data:
                pipeline = model_data["pipeline"]

                # Move model to CPU first to free MPS memory (critical step!)
                if hasattr(pipeline, "model"):
                    pipeline.model.cpu()  # Move to CPU first
                    del pipeline.model

                if hasattr(pipeline, "tokenizer"):
                    del pipeline.tokenizer

                if hasattr(pipeline, "_forward_params"):
                    del pipeline._forward_params

                # Delete the pipeline itself
                del model_data["pipeline"]
                del pipeline

            # Remove from our tracking dict
            del self.loaded_models[model_key]

        # Clear load times
        self.load_times.clear()

        # Also delete the loader instance to ensure no references remain
        if hasattr(self, 'loader'):
            del self.loader
            logger.info("  ✓ Deleted ModelLoader instance")

        # Force garbage collection to free memory immediately
        gc.collect()
        logger.info("  ✓ Ran garbage collection")

        # Clear GPU cache based on device type
        self._clear_gpu_cache()

        # Force macOS to release memory back to OS (only on macOS)
        force_memory_release()

        # Give the system a moment to release memory
        import time
        time.sleep(0.5)

        memory_after = self.get_memory_usage()
        memory_freed = memory_before - memory_after

        logger.info(
            f"✓ Cleanup complete: Unloaded {num_models} models, "
            f"freed ~{memory_freed:.1f} MB (~{memory_freed/1024:.2f} GB)"
        )


# Global model manager instance
model_manager = ModelManager()
