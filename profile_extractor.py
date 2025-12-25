
"""
profile_extractor.py
Reads project_description.txt, calls LLM to extract project_profile.json
"""

import json
from llm_utils import ask_llm_json, LLMError
PROMPT_TEMPLATE = """
You are an assistant that MUST output a single JSON object only (no prose).
Input: a free-form project description delimited by triple backticks.
Output: a JSON object with keys:
- name: short project name (string)
- budget_inr_per_month: integer (approx budget in INR per month)
- description: short summary (string)
- tech_stack
- non_functional_requirements: list of strings (could be empty)

Return only valid JSON. Do not include any extra text.



Now extract JSON from the project description below:
```{description}
"""

def extract_profile_from_text(description: str):
    prompt = PROMPT_TEMPLATE.format(description=description)
    parsed = ask_llm_json(prompt)

    if not isinstance(parsed, dict):
        raise ValueError("Profile extraction returned non-object.")
    required = ["name", "budget_inr_per_month", "description", "tech_stack", "non_functional_requirements"]
    for k in required:
        if k not in parsed:
            raise ValueError(f"Missing required key: {k} in profile")

    return parsed

def from_file(infile='data/project_description.txt', outfile='data/project_profile.json'):
    with open(infile, 'r', encoding='utf-8') as f:
        desc = f.read().strip()
    profile = extract_profile_from_text(desc)
    with open(outfile, 'w', encoding='utf-8') as f:
        json.dump(profile, f, indent=2)
    print(f"Saved project profile to {outfile}")
    return profile

