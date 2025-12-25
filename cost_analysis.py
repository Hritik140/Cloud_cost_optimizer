"""
cost_analysis.py
Performs cost aggregation and generates LLM-based optimization report
"""

import json
import os
from collections import defaultdict
from llm_utils import ask_llm_json


# ---- DEFAULT PATHS ----
DEFAULT_PROFILE_PATH = "data/project_profile.json"
DEFAULT_BILLING_PATH = "data/mock_billing.json"
DEFAULT_REPORT_PATH = "data/cost_optimization_report.json"

print("RUNNING:", os.path.abspath(__file__))

RECOMMENDATION_PROMPT = """
You are given an analyzed billing summary (JSON).

Return a JSON object with these fields:
- project_name
- analysis
- recommendations
- summary

recommendations: a list of cost optimization suggestions, each with:
- title
- current_cost
- potential_savings
- free_open_source_alternatives

Return JSON only.

INPUT:
<<<ANALYSIS_JSON>>>
"""


# ---------------- ANALYSIS ---------------- #

def analyze_billing(profile: dict, billing: list) -> dict:
    total = 0.0
    service_costs = defaultdict(float)

    for r in billing:
        try:
            cost = float(r.get("cost_inr", 0))
        except Exception:
            cost = 0.0

        total += cost
        service_costs[r.get("service", "unknown")] += cost

    budget = float(profile.get("budget_inr_per_month", 0))
    variance = total - budget

    return {
        "total_monthly_cost": round(total, 2),
        "budget": round(budget, 2),
        "budget_variance": round(variance, 2),
        "is_over_budget": total > budget,
        "service_costs": dict(service_costs),
        "high_cost_services": dict(
            sorted(service_costs.items(), key=lambda x: x[1], reverse=True)[:3]
        ),
    }


# ---------------- REPORT ---------------- #

def generate_report(
    profile_path=DEFAULT_PROFILE_PATH,
    billing_path=DEFAULT_BILLING_PATH,
    outfile=DEFAULT_REPORT_PATH,
):
    # Load inputs
    with open(profile_path, encoding="utf-8") as f:
        profile = json.load(f)

    with open(billing_path, encoding="utf-8") as f:
        billing = json.load(f)

    analysis = analyze_billing(profile, billing)

    payload = {
        "project_name": profile.get("name", "Unnamed Project"),
        "analysis": analysis,
        "billing_records": len(billing),
    }

    prompt = RECOMMENDATION_PROMPT.replace(
        "<<<ANALYSIS_JSON>>>",
        json.dumps(payload, indent=2),
    )

    parsed = ask_llm_json(prompt)

    # -------- HARD SAFETY GUARDS --------
    if not isinstance(parsed, dict):
        raise ValueError("LLM did not return a JSON object")

    if not isinstance(parsed.get("recommendations"), list):
        parsed["recommendations"] = []

    if not isinstance(parsed.get("summary"), dict):
        parsed["summary"] = {}

    # -------- ENRICH OUTPUT --------
    parsed["project_name"] = payload["project_name"]
    parsed["analysis"] = analysis

    # -------- AUTO SUMMARY --------
    total_savings = 0.0
    for r in parsed["recommendations"]:
        if isinstance(r, dict):
            try:
                total_savings += float(r.get("potential_savings", 0))
            except Exception:
                pass

    parsed["summary"].update({
        "total_potential_savings": round(total_savings, 2),
        "savings_percentage": round(
            (total_savings / analysis["total_monthly_cost"] * 100)
            if analysis["total_monthly_cost"] else 0,
            2,
        ),
        "recommendations_count": len(parsed["recommendations"]),
    })

    # -------- SAVE --------
    os.makedirs(os.path.dirname(outfile), exist_ok=True)
    with open(outfile, "w", encoding="utf-8") as f:
        json.dump(parsed, f, indent=2)

    print(f"Saved cost optimization report to {outfile}")
    return parsed


# ---------------- MAIN ---------------- #

if __name__ == "__main__":
    generate_report()
