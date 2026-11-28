# Open-Voice-Drafter (Production Setup)

Vendor-agnostic, compute-agnostic **Voice Intake & Grievance Drafter Agent** with a deterministic **Post-Call Request Processor**, **Local Vocabulary Expander/Trainer**, **WAV Replay Evaluation Gate**, and an **All-in-One 5-Workspace Studio UI**.

## Quickstart (Zero-Key Tier 0 CPU)

### Option A: Local Python (Instant — Zero API Keys Required)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.api.app:app --reload --port 8000
```
Open **http://localhost:8000** for the built-in 5-workspace Studio Console (Live Voice Studio, Component Lab, Observability & Metrics, Local Vocab Trainer, Ops Control Plane).

### Option B: Docker Compose
```bash
docker compose up --build
```
For full production infrastructure (PostGIS, HMAC Coturn, Prometheus, Grafana):
```bash
docker compose -f docker-compose.prod.yml up --build
```

### Option C: Standalone React + Vite Frontend (Dev Mode)
```bash
cd frontend
npm install
npm run dev
```

## Run Verification & Release Gates

```bash
# 1. Core + Integration unit tests
python3 -m unittest discover -s tests -v

# 2. Automated WAV Replay (16kHz, 8kHz, 30s silence) + Stateful DB Eval Gate
python3 eval/eval_gate.py
```

## Swapping to Tier 1 (Local Ollama/vLLM) or Tier 2 (Cloud APIs)

Edit `config/providers.yaml` or set environment variables—no code changes required:
```bash
export OVD_LLM_BASE_URL="http://localhost:11434/v1"
export OVD_LLM_MODEL="gemma3:4b"
uvicorn backend.api.app:app --port 8000
```
If the external LLM times out or fails, the circuit breaker falls back automatically to the Tier-0 CPU planner.
