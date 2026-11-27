# PulseStart

**WeMakeDevs × Flagsmith Hackathon 2026 — Track 01: Test Something Real**

PulseStart is an IoT developer onboarding experimentation platform that uses **Flagsmith Experimentation** and **real ESP32 firmware** (running in the **Wokwi ESP32 simulator** or on **physical ESP32 hardware**) to measure which onboarding experience produces a higher verified first-device-connection rate.

## Experiment Overview

- **Variation A (`traditional_docs`):** Conventional documentation-driven onboarding workflow.
- **Variation B (`guided_wizard`):** Interactive step-by-step setup wizard with validation and tailored firmware config generation.
- **Primary Conversion Metric (`connection_success`):** Recorded **exclusively by the FastAPI backend** after authenticating a live heartbeat from an ESP32 device via a per-device provisioning token—never from a browser button click.

## Repository Structure

```text
wemakedevs_Flagsmith/
├── frontend/          # React + TypeScript + Vite + Tailwind + shadcn/ui + Recharts
├── backend/           # FastAPI + Pydantic + SQLAlchemy (SQLite MVP) + Flagsmith Python SDK
├── firmware/          # PlatformIO Arduino C++ firmware (shared across Wokwi & physical ESP32)
├── wokwi/             # Wokwi diagram.json + wokwi.toml pointing to PlatformIO build output
├── docs/              # Architecture, experiment design, and Flagsmith setup verification
├── scripts/           # Helper verification scripts
├── .env.example       # Environment variable template (no secrets committed)
└── README.md
```

## Documentation

- [Architecture Specification](docs/architecture.md)
- [Experiment Design](docs/experiment-design.md)
- [Flagsmith Setup & Verification Guide](docs/flagsmith-setup.md)

## Security Rules

- Never commit `.env`, `firmware/include/secrets.h`, or SQLite `.db` files.
- Never place `FLAGSMITH_SERVER_KEY` or `FLAGSMITH_ORG_API_TOKEN` in `frontend/` or `firmware/`.
- Device connections authenticate using per-device provisioning tokens whose SHA-256 hashes are stored in SQLite.
