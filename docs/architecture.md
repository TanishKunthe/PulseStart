# PulseStart System Architecture

## 1. Architectural Principles

1. **Zero Simulated Hardware in Browser:** ESP32 execution runs exclusively in the Wokwi ESP32 simulator or on a physical ESP32 DevKit board using the same PlatformIO Arduino C++ codebase.
2. **Server-Authoritative Conversion Tracking:** The browser cannot trigger `connection_success`. Only an authenticated ESP32 heartbeat verified by FastAPI triggers the Flagsmith `connection_success` event for the originating `visitor_id`.
3. **Single Firmware Codebase:** `firmware/` builds for both Wokwi and physical ESP32 hardware, differing only in Wi-Fi credentials, target `BACKEND_BASE_URL`, and `CONNECTION_METHOD` (`wokwi` vs `physical`).
4. **Database Portability:** SQLite + SQLAlchemy with explicit transactions for device verification and conversion deduplication, abstracted behind `DATABASE_URL` so PostgreSQL can replace SQLite without schema rewrites.

## 2. High-Level Topology

```text
[Developer Browser (React + @flagsmith/flagsmith)]
   |-- Flagsmith identify(visitorId) + useExperiment("onboarding_experience")
   |-- Registers device via FastAPI -> receives device_id + one-time device_token
   |-- Polls GET /api/devices/{device_id}/status
   v
[FastAPI Backend + SQLite (SQLAlchemy)]
   |-- Stores device registrations, SHA-256 token hashes, heartbeats, telemetry, audit log
   |-- Validates ESP32 Bearer token on POST /api/devices/heartbeat & /telemetry
   |-- Emits track_event("connection_success", identifier=visitor_id) via Flagsmith Python SDK
   v
[ESP32 Device (Wokwi Simulator OR Physical ESP32 DevKit)]
   |-- Connects via Wi-Fi (Wokwi-GUEST ch 6 OR physical AP)
   |-- Sends HTTPS POST /api/devices/heartbeat & /telemetry with Bearer device_token
```

## 3. Communication Protocol Choice: HTTPS/REST

HTTPS/REST was selected over MQTT because:
- Wokwi's Public IoT Gateway supports outbound HTTP/HTTPS cleanly with ESP32 `HTTPClient` / `WiFiClientSecure`.
- No external MQTT broker needs to be provisioned, secured, or synchronized with FastAPI.
- Standard HTTP status codes (`200`, `401`, `422`) enable deterministic serial debugging and retry backoff.

## 4. Production Deployment Notes

- **Frontend:** Vercel (`VITE_FLAGSMITH_CLIENT_KEY`, `VITE_API_BASE_URL`).
- **Backend:** Single-instance Python host with **persistent volume** mounted for `pulsestart.db` (never rely on an ephemeral container filesystem for SQLite), or swap `DATABASE_URL` to managed PostgreSQL.
- **Wokwi Constraint:** Wokwi's free Public IoT Gateway can only reach publicly routable URLs (`https://...`), not `http://localhost:8000`. Use the deployed backend URL (or a temporary HTTPS tunnel during local development).
