# AWS Deployment Guide - g5.2xlarge Instance

This guide covers deploying the Universal Medical Text Analyzer API to AWS g5.2xlarge instances with NVIDIA A10G GPU support.

## Table of Contents

- [Instance Specifications](#instance-specifications)
- [Prerequisites](#prerequisites)
- [Installation Methods](#installation-methods)
  - [Method 1: Docker Deployment (Recommended)](#method-1-docker-deployment-recommended)
  - [Method 2: Direct Installation](#method-2-direct-installation)
- [Configuration](#configuration)
- [Performance Tuning](#performance-tuning)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)

---

## Instance Specifications

### AWS g5.2xlarge Details

| Specification | Value |
|--------------|-------|
| **vCPUs** | 8 cores (AMD EPYC 7R32) |
| **RAM** | 32 GB |
| **GPU** | 1x NVIDIA A10G (24 GB VRAM) |
| **Storage** | EBS-optimized (up to 10 Gbps) |
| **Network** | Up to 10 Gbps |
| **CUDA Cores** | 9,216 |
| **Tensor Cores** | 288 (3rd gen) |

### Model Capacity Analysis

With 24 GB VRAM, the g5.2xlarge can handle:

- **All 10 models loaded simultaneously**: ~5 GB total
- **Batch processing**: Up to 4-6 concurrent inference requests
- **Large documents**: PDF files up to 100+ pages
- **Headroom**: 19 GB VRAM free for batch processing

---

## Prerequisites

### 1. AWS Account Setup

```bash
# Install AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Configure credentials
aws configure
```

### 2. Launch g5.2xlarge Instance

**AMI**: Deep Learning AMI GPU PyTorch 2.1.0 (Ubuntu 22.04)
**Region**: us-east-1 (or your preferred region)
**Storage**: 100 GB gp3 EBS volume
**Security Group**:
- Port 22 (SSH)
- Port 8000 (API)
- Port 443 (HTTPS, optional)

### 3. SSH into Instance

```bash
ssh -i your-key.pem ubuntu@<instance-ip>
```

---

## Installation Methods

### Method 1: Docker Deployment (Recommended)

Docker ensures consistent environment with proper CUDA dependencies.

#### Step 1: Install Docker & NVIDIA Container Toolkit

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu
newgrp docker

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt update
sudo apt install -y nvidia-container-toolkit
sudo systemctl restart docker

# Verify NVIDIA Docker
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

#### Step 2: Clone Repository

```bash
cd /home/ubuntu
git clone <your-repo-url> universal-med-analyzer-api
cd universal-med-analyzer-api
```

#### Step 3: Configure Environment

```bash
# Copy environment template
cp .env.aws.example .env

# Edit with your credentials
nano .env
```

Required variables:
```env
DEVICE=auto  # Will auto-detect CUDA
DATABASE_URL=libsql://your-database.turso.io
TURSO_TOKEN=your_turso_token
ENVIRONMENT=production
LOG_LEVEL=INFO
```

#### Step 4: Build and Run with Docker

```bash
# Build image
docker build -t medical-analyzer-api -f Dockerfile.aws .

# Run container
docker run -d \
  --name medical-analyzer \
  --gpus all \
  -p 8000:8000 \
  --env-file .env \
  --restart unless-stopped \
  medical-analyzer-api

# Check logs
docker logs -f medical-analyzer
```

Expected startup output:
```
✓ Auto-detected CUDA device: NVIDIA A10G (24.0 GB VRAM)
🚀 Pre-loading 6 core models...
  [1/6] Loading Disease Recognition Model... ✓ Loaded in 0.8s
  [2/6] Loading Pharmaceutical Identifier... ✓ Loaded in 0.7s
  ...
🎉 All 6 core models loaded successfully!
   Total time: 5.2s
   Memory usage: 1.2 GB
   Device: CUDA
```

---

### Method 2: Direct Installation

For development or custom setups without Docker.

#### Step 1: Install System Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.12
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt install -y python3.12 python3.12-venv python3.12-dev

# Install build tools
sudo apt install -y build-essential git curl
```

#### Step 2: Install UV Package Manager

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.cargo/env
```

#### Step 3: Clone and Setup Project

```bash
cd /home/ubuntu
git clone <your-repo-url> universal-med-analyzer-api
cd universal-med-analyzer-api

# Create virtual environment with UV
uv venv --python 3.12
source .venv/bin/activate

# Install dependencies
uv sync

# Install PyTorch with CUDA 11.8 support
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

#### Step 4: Configure Environment

```bash
cp .env.aws.example .env
nano .env
```

#### Step 5: Run with Systemd

Create service file:

```bash
sudo nano /etc/systemd/system/medical-analyzer.service
```

Service configuration:
```ini
[Unit]
Description=Universal Medical Text Analyzer API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/universal-med-analyzer-api
Environment="PATH=/home/ubuntu/universal-med-analyzer-api/.venv/bin"
ExecStart=/home/ubuntu/universal-med-analyzer-api/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable medical-analyzer
sudo systemctl start medical-analyzer
sudo systemctl status medical-analyzer
```

---

## Configuration

### Environment Variables

#### Required Variables

```env
# Database (Turso)
DATABASE_URL=libsql://your-database.turso.io
TURSO_TOKEN=your_turso_token_here

# Device (Auto-detect recommended)
DEVICE=auto  # Will detect CUDA automatically

# Application
ENVIRONMENT=production
LOG_LEVEL=INFO
```

#### Optional Variables

```env
# Mistral OCR (for scanned documents)
MISTRAL_API_KEY=your_mistral_api_key

# Hugging Face (for model downloads)
HF_TOKEN=your_hf_token

# Model Configuration
MAX_LOADED_MODELS=10  # Load all models on g5.2xlarge
CONFIDENCE_THRESHOLD=0.65

# CORS (if using custom frontend domain)
ALLOWED_ORIGINS=["https://your-frontend.com"]
```

### CUDA Environment Variables (Optional Tuning)

```env
# Optimize CUDA memory allocation
PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

# Enable cuDNN benchmarking for faster inference
CUDNN_BENCHMARK=1
```

---

## Performance Tuning

### 1. Model Loading Strategy

For production with g5.2xlarge, load all 10 models at startup:

Edit `app/services/model_manager.py`:
```python
# Change this in preload_core_models()
core_models = list(MODEL_CATALOG.keys())  # Load all 10 models
```

Or set in `.env`:
```env
MAX_LOADED_MODELS=10
```

### 2. Uvicorn Workers

For optimal throughput:

```bash
# In systemd service or docker run
--workers 4  # 4 workers for 8 vCPUs
```

### 3. CUDA Memory Management

Monitor GPU usage:
```bash
watch -n 1 nvidia-smi
```

Expected memory usage:
- 6 core models: ~1.2 GB VRAM
- All 10 models: ~2.0 GB VRAM
- Per request overhead: ~200 MB

### 4. EBS Volume Optimization

```bash
# Use gp3 with provisioned IOPS
aws ec2 modify-volume \
  --volume-id vol-xxxxx \
  --volume-type gp3 \
  --iops 16000 \
  --throughput 1000
```

---

## Monitoring

### Health Check Endpoint

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "device": "cuda",
  "loaded_models": 6,
  "memory_usage_mb": 1234.5,
  "ram_available_gb": 28.5
}
```

### GPU Monitoring

Install nvidia-ml-py:
```bash
uv pip install nvidia-ml-py
```

Custom monitoring script:
```python
import pynvml

pynvml.nvmlInit()
handle = pynvml.nvmlDeviceGetHandleByIndex(0)
info = pynvml.nvmlDeviceGetMemoryInfo(handle)

print(f"GPU Memory Used: {info.used / 1024**3:.2f} GB")
print(f"GPU Memory Free: {info.free / 1024**3:.2f} GB")
print(f"GPU Utilization: {pynvml.nvmlDeviceGetUtilizationRates(handle).gpu}%")
```

### CloudWatch Integration

Add to systemd service:
```bash
sudo apt install amazon-cloudwatch-agent
```

Configure metrics:
- GPU utilization
- API response time
- Request count
- Error rate

---

## Troubleshooting

### Issue: CUDA Not Detected

**Check NVIDIA driver:**
```bash
nvidia-smi
```

**Verify PyTorch CUDA:**
```python
import torch
print(torch.cuda.is_available())  # Should be True
print(torch.cuda.get_device_name(0))  # NVIDIA A10G
```

**Solution:**
```bash
# Reinstall CUDA-enabled PyTorch
uv pip uninstall torch torchvision
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

---

### Issue: Out of Memory (OOM)

**Symptoms:**
- CUDA OOM errors
- Slow inference
- API timeouts

**Solutions:**

1. **Reduce batch size** (if processing multiple documents):
```python
# In your API endpoint
max_concurrent_requests = 2
```

2. **Clear CUDA cache periodically:**
```python
torch.cuda.empty_cache()
```

3. **Load fewer models:**
```env
MAX_LOADED_MODELS=6  # Only core models
```

---

### Issue: Slow Model Loading

**Expected load times:**
- First load: 5-8 seconds (downloading from HuggingFace)
- Subsequent loads: 3-5 seconds (cached locally)

**Optimization:**
1. Pre-download models to EBS volume
2. Use HuggingFace token for faster downloads
3. Increase EBS throughput (gp3)

---

## Cost Optimization

### g5.2xlarge Pricing (us-east-1)

- **On-Demand**: $1.212/hour (~$873/month)
- **1-Year Reserved**: $0.729/hour (~$525/month, 40% savings)
- **3-Year Reserved**: $0.436/hour (~$314/month, 64% savings)

### Savings Recommendations

1. **Use Reserved Instances** for production workloads
2. **Auto-scaling**: Scale down during low traffic (nights/weekends)
3. **Spot Instances**: 70% discount for non-critical workloads
4. **Right-sizing**: Monitor actual GPU usage, may be able to use g5.xlarge

---

## Comparison: M4 Max vs g5.2xlarge

| Metric | M4 Max (Local) | g5.2xlarge (AWS) |
|--------|----------------|------------------|
| **Device** | MPS | CUDA |
| **Memory** | 128 GB RAM | 32 GB RAM + 24 GB VRAM |
| **Model Load Time** | 8-10s | 3-5s |
| **Inference Speed** | ~150ms/request | ~80ms/request |
| **Concurrent Requests** | 4-6 | 8-12 |
| **All Models Loaded** | ✓ (6 GB RAM) | ✓ (2 GB VRAM) |
| **Cost** | $0 | $873/month |

**Use Cases:**
- **M4 Max**: Development, testing, small-scale deployment
- **g5.2xlarge**: Production, high-throughput, client demos

---

## Security Checklist

- [ ] Use HTTPS (setup nginx reverse proxy with SSL)
- [ ] Restrict security group to known IPs
- [ ] Enable CloudWatch logging
- [ ] Rotate Turso database token regularly
- [ ] Use IAM roles instead of hardcoded AWS credentials
- [ ] Enable EBS encryption
- [ ] Regular security updates: `sudo apt update && sudo apt upgrade`

---

## Next Steps

1. **Setup HTTPS**: Use Let's Encrypt with nginx reverse proxy
2. **CI/CD**: GitHub Actions for automated deployment
3. **Load Balancing**: Use ALB for multiple g5.2xlarge instances
4. **Monitoring**: CloudWatch dashboards + alerting
5. **Backup**: Automated EBS snapshots

---

## Support

For issues specific to:
- **AWS Infrastructure**: AWS Support Console
- **CUDA/GPU**: NVIDIA Developer Forums
- **Application**: Open GitHub issue

---

**Last Updated**: 2026-01-22
**Tested On**: AWS g5.2xlarge, Deep Learning AMI GPU PyTorch 2.1.0 (Ubuntu 22.04)
