
"""
utils.py - small helpers for reading/writing JSON and pretty printing
"""

import json
from tabulate import tabulate

def read_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_json(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2)

def pretty_recommendations(report):
    lines = []
    recs = report.get("recommendations", [])
    for i, r in enumerate(recs, 1):
        title = r.get("title", "")
        svc = r.get("service", "")
        curr = r.get("current_cost", "")
        save = r.get("potential_savings", "")
        lines.append([i, title, svc, curr, save])
    return tabulate(lines, headers=["#", "Title", "Service", "Current Cost", "Potential Savings"])