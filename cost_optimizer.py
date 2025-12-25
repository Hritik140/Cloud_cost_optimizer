"""
cost_optimizer.py - menu-driven CLI orchestrator
"""

import os
from profile_extractor import from_file as extract_profile_file
from billing_generator import generate_billing
from cost_analysis import generate_report
from utils import read_json, pretty_recommendations
import json

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
PROJECT_DESC = os.path.join(DATA_DIR, "project_description.txt")
PROFILE_JSON = os.path.join(DATA_DIR, "project_profile.json")
BILLING_JSON = os.path.join(DATA_DIR, "mock_billing.json")
REPORT_JSON = os.path.join(DATA_DIR, "cost_optimization_report.json")

MENU = """
AI-Powered Cloud Cost Optimizer
1. Enter new project description
2. Run Complete Cost Analysis (profile -> billing -> report)
3. View Recommendations
4. Export Report (JSON already saved)
5. Exit
Choose an option: """

def option_enter_description():
    print("Enter project description (end with a blank line). Example: 'A scalable food delivery app serving 10k users monthly. Budget INR 50000 ...'")
    lines = []
    while True:
        try:
            ln = input()
        except EOFError:
            break
        if ln.strip() == "" and lines:
            break
        lines.append(ln)
    desc = "\n".join(lines).strip()
    if not desc:
        print("No description entered.")
        return
    with open(PROJECT_DESC, 'w', encoding='utf-8') as f:
        f.write(desc)
    print(f"Saved description to {PROJECT_DESC}")
    try:
        extract_profile_file(PROJECT_DESC, PROFILE_JSON)
    except Exception as e:
        print("Profile extraction failed:", e)

def option_run_full_pipeline():
    # Step 1: ensure profile exists
    if not os.path.exists(PROFILE_JSON):
        if not os.path.exists(PROJECT_DESC):
            print("No project description found. Please run option 1 first.")
            return
        try:
            extract_profile_file(PROJECT_DESC, PROFILE_JSON)
        except Exception as e:
            print("Profile extraction failed:", e)
            return

    # Step 2: load profile
    with open(PROFILE_JSON, 'r', encoding='utf-8') as f:
        profile = json.load(f)

    # Step 3: billing
    try:
        generate_billing(profile, BILLING_JSON)
    except Exception as e:
        print("Billing generation failed:", e)
        return

    # Step 4: report
    try:
        generate_report()
    except Exception as e:
        print("Report generation failed:", e)
        return

    print("✅ Pipeline completed. Report saved.")


def option_view_recommendations():
    if not os.path.exists(REPORT_JSON):
        print("No report found. Run option 2 first.")
        return
    report = read_json(REPORT_JSON)
    print("\n=== Summary ===")
    print(f"Project: {report.get('project_name')}")
    analysis = report.get("analysis", {})
    print(f"Total Cost: {analysis.get('total_monthly_cost')} | Budget: {analysis.get('budget')} | Over budget: {analysis.get('is_over_budget')}")
    print("\n=== Recommendations ===")
    print(pretty_recommendations(report))
    print("\nTo view full JSON report open", REPORT_JSON)

def option_export_report():
    if not os.path.exists(REPORT_JSON):
        print("No report to export.")
        return
    print("Report is already saved to", REPORT_JSON)

def main():
    while True:
        choice = input(MENU).strip()
        if choice == "1":
            option_enter_description()
        elif choice == "2":
            option_run_full_pipeline()
        elif choice == "3":
            option_view_recommendations()
        elif choice == "4":
            option_export_report()
        elif choice == "5":
            print("Bye.")
            break
        else:
            print("Choose 1-5.")

if __name__ == "__main__":
    main()