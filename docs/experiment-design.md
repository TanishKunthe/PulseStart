# PulseStart Experiment Design

## Hypothesis

Developers assigned to **Variation B (`guided_wizard`)** will achieve a higher verified first-device-connection rate (`connection_success`) than developers assigned to **Variation A (`traditional_docs`)**.

## Experiment Configuration

- **Feature Flag Key:** `onboarding_experience` (Multivariate Flag)
- **Control / Variation A:** `"traditional_docs"` (50% traffic weight)
- **Treatment / Variation B:** `"guided_wizard"` (50% traffic weight)
- **Identity Strategy:** Stable anonymous `visitor_id` (`ps_visitor_<uuidv4>`) stored in `localStorage` and passed to `flagsmith.identify(visitor_id)`.

## Event & Metric Separation

| Stage | Event Name | Emitted By | Purpose & Safeguards |
| :--- | :--- | :--- | :--- |
| Assignment | `identify(visitor_id)` | Frontend SDK | Deterministic bucketing across sessions |
| Exposure | `$flag_exposure` | Frontend SDK (`useExperiment`) | Triggered only upon entering the onboarding experience |
| Config Built | `firmware_config_generated` | Frontend SDK | Diagnostic funnel step |
| Attempt | `device_connection_attempt` | Frontend / Backend | Diagnostic step when verification polling or auth begins |
| Failure | `device_connection_failed` | Backend | Invalid token, malformed payload, or device verification failure |
| Abandon | `onboarding_abandon` | Frontend SDK | Explicit exit or unverified `pagehide` beacon |
| **Conversion** | **`connection_success`** | **FastAPI Backend ONLY** | **Sent once per `(visitor_id, device_id)` inside a DB transaction after verified ESP32 heartbeat** |

## Statistical Integrity & Test Data Isolation

- The Analytics Dashboard separates **Local Operational Metrics** (SQLite telemetry & verification counts) from **Flagsmith Experiment Results** (Bayesian stats from Flagsmith when available).
- No statistical significance or winner is claimed without sufficient Flagsmith Bayesian evidence.
- Developer-generated test traffic is marked `is_test_data = true` and excluded from real conversion claims.
