#!/usr/bin/env python3
"""Build public-safe dashboard telemetry JSON (counts and gates only).

Never publishes endpoints, URLs, quota, or internal state: this
repository and its Pages dashboard are public.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def gh_json(args):
    try:
        out = subprocess.check_output(["gh", *args], text=True, timeout=15)
        return json.loads(out)
    except Exception:
        return {}


def build_payload(env, open_prs, ready, needs_human):
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": env,
        "doc": {
            "open_prs": len(open_prs) if isinstance(open_prs, list) else 0,
            "ready_queue": len(ready) if isinstance(ready, list) else 0,
            "needs_human": (len(needs_human)
                            if isinstance(needs_human, list) else 0),
        },
        "soc": {
            "gates_enforced": ["Day-1-TDD", "WPCS", "Gitleaks",
                               "Semgrep", "Trivy", "Zizmor",
                               "Playwright-E2E"],
            "prod_human_approval": "required (repository owner)",
            "last_pipeline_env": env,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", default="dev")
    parser.add_argument("--out", default="docs/dashboard/telemetry.json")
    args = parser.parse_args()
    payload = build_payload(
        args.env,
        gh_json(["pr", "list", "--state", "open", "--json", "number"]),
        gh_json(["issue", "list", "--label", "ready", "--json", "number"]),
        gh_json(["issue", "list", "--label", "needs-human",
                 "--json", "number"]),
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

