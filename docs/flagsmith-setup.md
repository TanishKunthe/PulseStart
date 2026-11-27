# Flagsmith Cloud Setup & Verification Guide

Follow this checklist to configure Flagsmith Cloud for PulseStart and verify whether **Multivariate Flags**, **Experimentation (Beta)**, and the **Managed Warehouse** are active on your account before Phase 2.

---

## 1. Plan & Feature Availability (Verified Against Official Docs)

| Capability | Plan Requirement | Notes |
| :--- | :--- | :--- |
| **Multivariate Flags** | **All plans (including Free)** | Required for 50/50 split between `"traditional_docs"` and `"guided_wizard"`. |
| **Native Experimentation (Beta) & Managed Warehouse** | **Flagsmith Cloud Experimentation-enabled plan** (Scale-Up / Enterprise or active hackathon/trial enablement) | Required to define Experiment Metrics, run the Bayesian stats engine inside Flagsmith, and ingest SDK `trackEvent` / `$flag_exposure` events into Flagsmith's Managed Warehouse. |
| **Client-side & Server-side Environment Keys** | **All plans** | Available in Project → Environment Settings → Keys. |
| **Organization API Token** | **Optional** | Only required if the backend queries the Management API (`GET /api/v1/environments/{env_key}/experiments/{id}/results/`). Do **not** create one until confirmed needed, and use a restricted/read-only role if your plan supports RBAC. |

---

## 2. Step-by-Step Verification in Flagsmith Cloud

1. **Create Project & Environment**
   - Sign in to [Flagsmith Cloud](https://app.flagsmith.com/).
   - Create a project named `PulseStart` and select the `Development` (or `Production`) environment.

2. **Check Managed Warehouse Support**
   - Go to **Environment Settings → Warehouse** (or **Integrations → Data Warehouses**).
   - Look for **Flagsmith Managed Warehouse** → click **Select Flagsmith → Enable**.
   - **Check:** If your account shows an upgrade prompt or does not allow enabling the Managed Warehouse (or BYO ClickHouse/Databricks), note this before Phase 2—multivariate flags and local backend tracking will still work, while native Flagsmith Experimentation requires an active warehouse connection.

3. **Create the Multivariate Flag (`onboarding_experience`)**
   - Go to **Features → Create Feature**.
   - ID / Name: `onboarding_experience`.
   - Set **Feature Value** (Control / Default): `"traditional_docs"`.
   - Enable the feature flag in your target environment.
   - Open the **Multivariate** section and add two variations:
     - Variation 1 (Control): `traditional_docs` — **50%**
     - Variation 2 (Treatment): `guided_wizard` — **50%**

4. **Create Experiment Metrics & Experiment (Requires Warehouse Enabled)**
   - Go to **Experimentation → Metrics → Create Metric** and register:
     - `connection_success` (Primary conversion metric, Occurrence / Conversion)
     - `onboarding_abandon` (Secondary metric)
     - Optional diagnostic metrics: `firmware_config_generated`, `device_connection_attempt`, `device_connection_failed`
   - Go to **Experimentation → Create Experiment**:
     - Select feature `onboarding_experience`.
     - Select `connection_success` as primary metric.
     - Start the experiment.

5. **Copy Keys Safely**
   - Copy `.env.example` to `.env` (and keep `.env` untracked by Git).
   - Paste **Client-side Environment Key** → `VITE_FLAGSMITH_CLIENT_KEY`
   - Paste **Server-side Environment Key** → `FLAGSMITH_SERVER_KEY`
   - Leave `FLAGSMITH_ORG_API_TOKEN` blank for now unless we enable Management API results syncing in Phase 6.

---

## 3. Run the Phase 1 Verification Script

Once you populate `.env` with your `VITE_FLAGSMITH_CLIENT_KEY` and `FLAGSMITH_SERVER_KEY`, run:

```powershell
python scripts/verify_flagsmith.py
```

This script verifies (read-only, zero secret leakage):
- Both Environment Keys authenticate against Flagsmith Edge API.
- The `onboarding_experience` feature flag exists, is enabled, and returns multivariate splits (`traditional_docs` / `guided_wizard`) for distinct test identities.
- Whether `FLAGSMITH_ORG_API_TOKEN` is configured (optional) and, if present, checks whether the Experimentation Management API endpoint is reachable on your project.
