"""Phase 1 Flagsmith verification helper (standard library only, no secrets printed)."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def http_get_json(url: str, headers: dict[str, str]) -> tuple[int, dict | list | str]:
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return exc.code, body
    except urllib.error.URLError as exc:
        return 0, str(exc.reason)


def check_environment_key(label: str, key: str, api_url: str, flag_name: str) -> bool:
    if not key or key.startswith("your_flagsmith_"):
        print(f"[SKIP] {label}: not configured in .env")
        return False

    base = api_url.rstrip("/")
    observed_values: set[str] = set()
    for idx in range(1, 7):
        identity = f"ps_verify_probe_{idx}"
        status, data = http_get_json(
            f"{base}/identities/?identifier={identity}",
            {"X-Environment-Key": key, "Accept": "application/json"},
        )
        if status != 200 or not isinstance(data, dict):
            print(f"[FAIL] {label}: HTTP {status} when querying identities")
            return False

        flags = data.get("flags", [])
        match = next(
            (f for f in flags if f.get("feature", {}).get("name") == flag_name),
            None,
        )
        if match is None:
            print(
                f"[WARN] {label}: key valid, but flag '{flag_name}' was not found in environment."
            )
            return False
        if not match.get("enabled"):
            print(f"[WARN] {label}: flag '{flag_name}' exists but is disabled.")
        observed_values.add(str(match.get("feature_state_value")))

    print(
        f"[OK]   {label}: flag '{flag_name}' reachable. Sampled values across 6 probe IDs: {sorted(observed_values)}"
    )
    return True


def check_management_api(org_token: str, env_api_key: str) -> None:
    if not org_token:
        print("[INFO] FLAGSMITH_ORG_API_TOKEN not set (optional for Phase 1; skipped).")
        return
    if not env_api_key:
        print("[WARN] FLAGSMITH_ORG_API_TOKEN is set, but FLAGSMITH_ENVIRONMENT_API_KEY is missing.")
        return

    url = f"https://api.flagsmith.com/api/v1/environments/{env_api_key}/experiments/"
    status, data = http_get_json(
        url,
        {"Authorization": f"Api-Key {org_token}", "Accept": "application/json"},
    )
    if status == 200:
        count = len(data.get("results", data)) if isinstance(data, dict | list) else "?"
        print(f"[OK]   Management API reachable for experiments (items: {count}).")
    else:
        print(f"[WARN] Management API returned HTTP {status}. Verify token permissions or plan availability.")


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    load_dotenv(root / ".env")

    api_url = os.environ.get("FLAGSMITH_API_URL", "https://edge.api.flagsmith.com/api/v1/")
    flag_name = os.environ.get("FLAGSMITH_EXPERIMENT_FLAG", "onboarding_experience")
    client_key = os.environ.get("VITE_FLAGSMITH_CLIENT_KEY", "")
    server_key = os.environ.get("FLAGSMITH_SERVER_KEY", "")
    org_token = os.environ.get("FLAGSMITH_ORG_API_TOKEN", "")
    env_api_key = os.environ.get("FLAGSMITH_ENVIRONMENT_API_KEY", "")

    print("PulseStart Phase 1 — Flagsmith Configuration Check")
    print("=" * 52)
    c_ok = check_environment_key("Client-side Key", client_key, api_url, flag_name)
    s_ok = check_environment_key("Server-side Key", server_key, api_url, flag_name)
    check_management_api(org_token, env_api_key)

    return 0 if (c_ok and s_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
