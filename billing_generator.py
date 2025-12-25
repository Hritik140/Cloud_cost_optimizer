"""
billing_generator.py
Generates mock_billing.json (12-20 records) from project_profile.json via LLM.
STRICT MODE — fails if LLM output is invalid.
"""

import os
import json
from llm_utils import ask_llm_json

PROMPT = """
You are to generate realistic cloud billing mock data as a JSON ARRAY.

Rules (ABSOLUTE):
- Output MUST be a JSON array ([])
- NO markdown
- NO explanation
- NO text outside JSON
- Produce BETWEEN 12 AND 20 records ONLY

Each record MUST contain:
month (YYYY-MM),
service,
resource_id,
region,
usage_type,
usage_quantity,
unit,
cost_inr,
desc

Project profile:
{profile}
"""

def generate_billing(profile: dict, outfile="data/mock_billing.json"):
    prompt = PROMPT.format(profile=json.dumps(profile, indent=2))

    billing = ask_llm_json(prompt)

    if not isinstance(billing, list):
        raise ValueError("Billing output must be a JSON array")

    if not (12 <= len(billing) <= 20):
        raise ValueError(f"Invalid billing record count: {len(billing)}")

    for i, r in enumerate(billing):
        if not isinstance(r, dict):
            raise ValueError(f"Billing record {i} is not an object")

    os.makedirs(os.path.dirname(outfile), exist_ok=True)
    with open(outfile, "w", encoding="utf-8") as f:
        json.dump(billing, f, indent=2)

    print(f"Saved mock billing to {outfile}")
    return billing


if __name__ == "__main__":
    profile_path = "data/project_profile.json"
    if not os.path.exists(profile_path):
        raise SystemExit("Missing project_profile.json")

    with open(profile_path, "r", encoding="utf-8") as f:
        profile = json.load(f)

    generate_billing(profile)
